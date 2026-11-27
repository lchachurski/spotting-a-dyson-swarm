#!/usr/bin/env python3
"""spectra.py: the SPHEREx spectrum of a star, built from the spectral images at the archive.

SPHEREx has no catalogue of stars with spectra yet. Each star was photographed a few hundred times, every time through
a different colour of a filter whose colour changes across the detector. This tool finds those images, reads only the
few hundred kilobytes around the star from each (not the 62 MB file), and measures the star's brightness in each one.
One row per image: time, wavelength, brightness.

    python spectra.py list  --ra 301.5644 --dec 44.4568              # how many images, when, which detector
    python spectra.py star  --name boyajian --ra 301.5644 --dec 44.4568 --out out_pilot
    python spectra.py batch --list pilot.txt --out out_pilot         # lines: name ra dec [pm_ra pm_dec in mas/yr]

Where the data come from:
- the list of images: IRSA's image search (SIA2), collections spherex_dr1 and spherex_qr3;
- the pixels: IRSA's public mirror of the same files (nasa-irsa-spherex), read by byte range. No account, no cost.

What is measured in each image: the sum of a 5 x 5 pixel box (31 arcseconds) around the star's catalogued position,
minus the local background from the ring of pixels around it. 3 x 3 and 7 x 7 sums are kept for comparison.
This is plain aperture photometry, cruder than the archive's own tool (which fits the shape of the star's image);
see notes/idea-3-colour-cutoff for how the two compare.
"""
import argparse, csv, http.client, io, json, os, subprocess, sys, threading, time, urllib.parse, warnings
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS, FITSFixedWarning

warnings.simplefilter('ignore', FITSFixedWarning)

VERSION = 1
HOST = 'nasa-irsa-spherex.s3.amazonaws.com'
SIA = 'https://irsa.ipac.caltech.edu/SIA'
COLLECTIONS = ('spherex_dr1', 'spherex_qr3')
N = 2040                      # detector width and height in pixels
HALF = 7                      # stamp is 15 x 15 pixels
BLOCK = 2880
EPOCH_MJD = 57388.5           # Gaia DR3 positions are for 2016.0
# flag bits (from the FLAGS header of the images)
BITS = {'TRANSIENT': 0, 'OVERFLOW': 1, 'SUR_ERROR': 2, 'NONFUNC': 6, 'DICHROIC': 7, 'MISSING_DATA': 9, 'HOT': 10, 'COLD': 11, 'FULLSAMPLE': 12, 'PHANMISS': 14,
        'NONLINEAR': 15, 'PERSIST': 17, 'OUTLIER': 19, 'CROSSTALK': 20, 'SOURCE': 21, 'GHOST': 22, 'GHOST_FPA': 23, 'GHOST_EXT': 24, 'STREAK': 25, 'BLOOM': 26,
        'SNOWBALL': 27, 'HALO': 28}
# a pixel with any of these is not trusted
BAD = sum(1 << BITS[k] for k in ('TRANSIENT', 'OVERFLOW', 'SUR_ERROR', 'NONFUNC', 'MISSING_DATA', 'HOT', 'COLD', 'NONLINEAR', 'PERSIST', 'OUTLIER', 'GHOST', 'GHOST_FPA',
                                 'GHOST_EXT', 'STREAK', 'BLOOM', 'SNOWBALL'))
SOURCE = 1 << BITS['SOURCE']
FIELDS = ['name', 'collection', 'obs_id', 'det', 'mjd', 'x', 'y', 'wave_um', 'band_um', 'f3_ujy', 'f5_ujy', 'f7_ujy', 'e5_ujy', 'bkg_mjysr', 'bkg_rms', 'n_ring',
          'bad_core', 'bad_ap', 'flags_ap', 'dx_c', 'dy_c', 'peak_frac', 'omega_as2', 'psf_fwhm']

_local = threading.local()
_bytes = [0]
_lock = threading.Lock()


def fetch(key, start, n=None, tries=4):
    """Bytes start .. start+n-1 of a file on the mirror; a negative start means the last -start bytes."""
    hdr = {'Range': 'bytes=%d-%d' % (start, start + n - 1) if start >= 0 else 'bytes=%d' % start, 'User-Agent': 'python-range-reader'}
    for k in range(tries):
        try:
            c = getattr(_local, 'c', None)
            if c is None:
                c = _local.c = http.client.HTTPSConnection(HOST, timeout=60)
            c.request('GET', '/' + urllib.parse.quote(key), headers=hdr)
            r = c.getresponse(); d = r.read()
            if r.status != 206:
                raise IOError('http %d' % r.status)
            with _lock:
                _bytes[0] += len(d)
            return d
        except Exception:
            _local.c = None
            if k == tries - 1:
                raise
            time.sleep(1 + 2 * k)


def header_from(buf):
    """Parse one FITS header at the start of buf. Returns (header, its length in bytes) or (None, 0) if the END card is not in buf."""
    for i in range(0, len(buf) - 79, 80):
        if buf[i:i + 8] == b'END     ':
            n = (i // BLOCK + 1) * BLOCK
            return fits.Header.fromstring(buf[:n].decode('ascii', 'replace')), n
    return None, 0


def header_at(key, off, first=8 * BLOCK, buf=b''):
    """Header that starts at byte off. Returns (header, length, the bytes read so far from off)."""
    if not buf:
        buf = fetch(key, off, first)
    while True:
        h, n = header_from(buf)
        if h is not None:
            return h, n, buf
        buf += fetch(key, off + len(buf), 8 * BLOCK)


def rice_rows(raw, lengths):
    try:
        from astropy.io.fits.hdu.compressed._codecs import Rice1
    except ImportError:                                 # older astropy keeps it elsewhere
        from astropy.io.fits._tiled_compression.codecs import Rice1
    codec, out, p = Rice1(blocksize=32, bytepix=4, tilesize=N), [], 0
    for n in lengths:
        out.append(np.asarray(codec.decode(np.frombuffer(raw[p:p + n], np.uint8))).astype(np.int64)); p += n
    return np.array(out)


def lookup(tab, x, y):
    """Wavelength and bandwidth at 0-based pixel (x, y) from the 9 x 9 table in the image (bilinear, as the header says)."""
    X, Y, V = tab
    fx, fy = x + 1.0, y + 1.0
    i = int(np.clip(np.searchsorted(X, fx) - 1, 0, len(X) - 2)); j = int(np.clip(np.searchsorted(Y, fy) - 1, 0, len(Y) - 2))
    u = (fx - X[i]) / (X[i + 1] - X[i]); v = (fy - Y[j]) / (Y[j + 1] - Y[j])
    return (1 - u) * (1 - v) * V[j, i] + u * (1 - v) * V[j, i + 1] + (1 - u) * v * V[j + 1, i] + u * v * V[j + 1, i + 1]


def measure(img, var, flg, dx, dy):
    """Aperture sums on a 15 x 15 stamp centred on the pixel that holds the star. Brightness in MJy/sr summed over pixels."""
    c = HALF
    yy, xx = np.mgrid[:2 * HALF + 1, :2 * HALF + 1]
    ring = (np.maximum(abs(yy - c), abs(xx - c)) > 4) & np.isfinite(img) & ((flg & (BAD | SOURCE)) == 0)
    v = img[ring]
    if len(v) < 20:                                    # crowded field: fall back to every finite ring pixel that is not bad
        ring = (np.maximum(abs(yy - c), abs(xx - c)) > 4) & np.isfinite(img) & ((flg & BAD) == 0)
        v = img[ring]
    if len(v) < 20:
        return None
    for _ in range(4):
        m, s = np.median(v), 1.4826 * np.median(abs(v - np.median(v)))
        keep = abs(v - m) < 3 * max(s, 1e-9)
        if keep.all():
            break
        v = v[keep]
    bkg, rms, nring = float(np.median(v)), float(1.4826 * np.median(abs(v - np.median(v)))), len(v)
    out = {'bkg': bkg, 'rms': rms, 'n_ring': nring}
    for h in (1, 2, 3):
        box = img[c - h:c + h + 1, c - h:c + h + 1]
        out['s%d' % (2 * h + 1)] = float(np.sum(box - bkg)) if np.isfinite(box).all() else float('nan')
    box, vbox = img[c - 2:c + 3, c - 2:c + 3] - bkg, var[c - 2:c + 3, c - 2:c + 3]
    out['e5'] = float(np.sqrt(np.nansum(vbox) + 25 * 25 * rms ** 2 / nring))
    out['bad_core'] = int(((flg[c - 1:c + 2, c - 1:c + 2] & BAD) != 0).sum())
    out['bad_ap'] = int(((flg[c - 2:c + 3, c - 2:c + 3] & BAD) != 0).sum())
    out['flags_ap'] = int(np.bitwise_or.reduce(flg[c - 2:c + 3, c - 2:c + 3].ravel()))
    tot = np.sum(box)
    if np.isfinite(tot) and tot > 0:
        y5, x5 = np.mgrid[-2:3, -2:3]
        out['dx_c'], out['dy_c'] = float(np.sum(box * x5) / tot - dx), float(np.sum(box * y5) / tot - dy)
        out['peak'] = float(box[2, 2] / tot)
    else:
        out['dx_c'] = out['dy_c'] = out['peak'] = float('nan')
    return out


def read_image(rec, ra, dec, pm=(0.0, 0.0), keep_stamp=False):
    """One image: find the star, read 15 rows of the image, of the flags and of the variance, measure. Returns a row or a reason."""
    key = rec['key']
    buf = fetch(key, 0, 12 * BLOCK)
    h0, n0 = header_from(buf)
    h1, n1, _ = header_at(key, n0, buf=buf[n0:])
    data0 = n0 + n1
    if (h1.get('BITPIX'), h1.get('NAXIS1'), h1.get('NAXIS2')) != (-32, N, N):
        return 'unexpected image layout'
    mjd = float(h1.get('MJD-AVG', h1.get('MJD-OBS')))
    yr = (mjd - EPOCH_MJD) / 365.25
    d = dec + pm[1] * yr / 3.6e6
    r = ra + pm[0] * yr / 3.6e6 / max(np.cos(np.radians(dec)), 1e-6)
    hw = fits.Header()
    for k in h1:                                       # the sky part of the header only; the wavelength part needs a table
        if k and not k.endswith(('W', 'A')) and (k.startswith(('CRPIX', 'CRVAL', 'CDELT', 'CTYPE', 'CUNIT', 'PC', 'CD', 'LONPOLE', 'LATPOLE', 'RADESYS', 'A_', 'B_',
                                                                  'AP_', 'BP_')) or k in ('WCSAXES', 'NAXIS', 'NAXIS1', 'NAXIS2')):
            hw[k] = h1[k]
    hw['WCSAXES'] = 2
    w = WCS(hw)
    x, y = [float(v) for v in w.all_world2pix(r, d, 0)]
    xi, yi = int(round(x)), int(round(y))
    if not (HALF <= xi < N - HALF and HALF <= yi < N - HALF):
        return 'star too close to the edge'
    y0 = yi - HALF
    rows = 2 * HALF + 1
    img = np.frombuffer(fetch(key, data0 + y0 * N * 4, rows * N * 4), '>f4').reshape(rows, N)[:, xi - HALF:xi + HALF + 1].astype(float)
    # flags: one compressed row per table row
    fo = data0 + N * N * 4
    hf, nf, bf = header_at(key, fo, first=6 * BLOCK + N * 8 + BLOCK)
    if hf.get('ZCMPTYPE') != 'RICE_1' or hf.get('ZTILE1') != N or hf.get('NAXIS1') != 8:
        return 'unexpected flags layout'
    if len(bf) < nf + N * 8:
        bf += fetch(key, fo + len(bf), nf + N * 8 - len(bf))
    desc = np.frombuffer(bf[nf:nf + N * 8], '>i4').reshape(N, 2)
    heap = fo + nf + hf.get('THEAP', N * 8)
    a, b = int(desc[y0, 1]), int(desc[y0 + rows - 1, 1] + desc[y0 + rows - 1, 0])
    lens = desc[y0:y0 + rows, 0]
    if b - a != int(lens.sum()):
        return 'flags rows not stored in order'
    flg = rice_rows(fetch(key, heap + a, b - a), lens)[:, xi - HALF:xi + HALF + 1]
    # variance
    vo = fo + nf + (N * 8 + hf['PCOUNT'] + BLOCK - 1) // BLOCK * BLOCK
    hv, nv, _ = header_at(key, vo, first=5 * BLOCK)
    if hv.get('EXTNAME') != 'VARIANCE' or hv.get('BITPIX') != -32:
        return 'unexpected variance layout'
    var = np.frombuffer(fetch(key, vo + nv + y0 * N * 4, rows * N * 4), '>f4').reshape(rows, N)[:, xi - HALF:xi + HALF + 1].astype(float)
    # wavelength table: the last two blocks of the file
    tail = fetch(key, -2 * BLOCK)
    t = fits.BinTableHDU.fromstring(tail).data
    tab = (np.asarray(t['X'][0], float), np.asarray(t['Y'][0], float), np.asarray(t['VALUES'][0], float))
    wave, band = lookup(tab, x, y)
    # size of a pixel on the sky here
    p = w.all_pix2world([[x - .5, y], [x + .5, y], [x, y - .5], [x, y + .5]], 0)
    cd = np.cos(np.radians(d))
    ex = ((p[1, 0] - p[0, 0]) * cd, p[1, 1] - p[0, 1]); ey = ((p[3, 0] - p[2, 0]) * cd, p[3, 1] - p[2, 1])
    omega_as2 = abs(ex[0] * ey[1] - ex[1] * ey[0]) * 3600.0 ** 2
    m = measure(img, var, flg, x - xi, y - yi)
    if m is None:
        return 'no usable background'
    k = omega_as2 / 206264.806 ** 2 * 1e12             # MJy/sr summed over pixels -> microjansky
    row = {'collection': rec['collection'], 'obs_id': rec['obs_id'], 'det': rec['det'], 'mjd': round(mjd, 5), 'x': round(x, 2), 'y': round(y, 2),
           'wave_um': round(float(wave), 5), 'band_um': round(float(band), 5), 'f3_ujy': round(m['s3'] * k, 2), 'f5_ujy': round(m['s5'] * k, 2),
           'f7_ujy': round(m['s7'] * k, 2), 'e5_ujy': round(m['e5'] * k, 2), 'bkg_mjysr': round(m['bkg'], 5), 'bkg_rms': round(m['rms'], 5), 'n_ring': m['n_ring'],
           'bad_core': m['bad_core'], 'bad_ap': m['bad_ap'], 'flags_ap': m['flags_ap'], 'dx_c': round(m['dx_c'], 3), 'dy_c': round(m['dy_c'], 3),
           'peak_frac': round(m['peak'], 4), 'omega_as2': round(omega_as2, 4), 'psf_fwhm': h1.get('PSF_FWHM')}
    if keep_stamp:
        row['_stamp'] = (img, var, flg)
    return row


def sia(ra, dec, dets=None):
    """Images that cover a position, from IRSA's image search. curl is used because this Python lacks one certificate of that server."""
    out = []
    for col in COLLECTIONS:
        url = '%s?COLLECTION=%s&POS=circle+%.6f+%.6f+0.0003&RESPONSEFORMAT=CSV' % (SIA, col, ra, dec)
        for k in range(3):
            p = subprocess.run(['curl', '-s', '-m', '180', url], capture_output=True, text=True)
            if p.returncode == 0 and p.stdout.startswith('s_ra'):
                break
            time.sleep(3)
        else:
            raise IOError('image search failed for %s' % col)
        for r in csv.DictReader(io.StringIO(p.stdout)):
            det = int(r['energy_bandpassname'].split('-D')[1])
            if dets and det not in dets:
                continue
            out.append({'key': r['access_url'].split('/ibe/data/spherex/', 1)[1], 'det': det, 'collection': col, 'obs_id': r['obs_id'], 't_min': float(r['t_min'])})
    return sorted(out, key=lambda r: r['t_min'])


def run_star(name, ra, dec, out, pm=(0.0, 0.0), dets=(1, 2), threads=8, quiet=False):
    t0, b0 = time.time(), _bytes[0]
    recs = sia(ra, dec, dets)
    rows, why = [], {}

    def one(rec):
        try:
            return read_image(rec, ra, dec, pm)
        except Exception as e:
            return 'error: %s %s' % (type(e).__name__, str(e)[:60])
    with ThreadPoolExecutor(threads) as ex:
        for res in ex.map(one, recs):
            if isinstance(res, dict):
                res['name'] = name; rows.append(res)
            else:
                why[res] = why.get(res, 0) + 1
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, name + '.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, FIELDS); w.writeheader(); w.writerows(sorted(rows, key=lambda r: r['wave_um']))
    meta = {'name': name, 'ra': ra, 'dec': dec, 'pm_mas_yr': list(pm), 'version': VERSION, 'detectors': list(dets), 'images_listed': len(recs), 'images_measured': len(rows),
            'not_measured': why, 'megabytes': round((_bytes[0] - b0) / 1e6, 1), 'seconds': round(time.time() - t0, 1)}
    json.dump(meta, open(os.path.join(out, name + '.json'), 'w'), indent=1)
    if not quiet:
        print('%-22s %4d images listed, %4d measured, %6.1f MB, %5.1f s  %s' % (name, len(recs), len(rows), meta['megabytes'], meta['seconds'], why or ''), flush=True)
    return meta


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    for c in ('list', 'star'):
        p = sub.add_parser(c)
        p.add_argument('--ra', type=float, required=True); p.add_argument('--dec', type=float, required=True)
        p.add_argument('--det', default='1,2')
        if c == 'star':
            p.add_argument('--name', required=True); p.add_argument('--out', default='out_pilot'); p.add_argument('--pm', default='0,0')
            p.add_argument('--threads', type=int, default=8)
    p = sub.add_parser('batch')
    p.add_argument('--list', required=True); p.add_argument('--out', default='out_pilot'); p.add_argument('--det', default='1,2')
    p.add_argument('--threads', type=int, default=8); p.add_argument('--redo', action='store_true')
    a = ap.parse_args()
    dets = tuple(int(v) for v in a.det.split(',')) if a.det != 'all' else (1, 2, 3, 4, 5, 6)
    if a.cmd == 'list':
        recs = sia(a.ra, a.dec, dets)
        print('%d images' % len(recs))
        for d in sorted(set(r['det'] for r in recs)):
            t = [r['t_min'] for r in recs if r['det'] == d]
            print('  detector %d: %d images, MJD %.1f to %.1f' % (d, len(t), min(t), max(t)))
    elif a.cmd == 'star':
        run_star(a.name, a.ra, a.dec, a.out, tuple(float(v) for v in a.pm.split(',')), dets, a.threads)
    else:
        t0 = time.time()
        for line in open(a.list):
            v = line.split('#')[0].split()
            if len(v) < 3:
                continue
            if not a.redo and os.path.exists(os.path.join(a.out, v[0] + '.json')):
                continue
            pm = (float(v[3]), float(v[4])) if len(v) >= 5 else (0.0, 0.0)
            try:
                run_star(v[0], float(v[1]), float(v[2]), a.out, pm, dets, a.threads)
            except Exception as e:
                print('%-22s FAILED %s %s' % (v[0], type(e).__name__, e), flush=True)
        print('done: %.1f MB read, %.0f s' % (_bytes[0] / 1e6, time.time() - t0))


if __name__ == '__main__':
    main()
