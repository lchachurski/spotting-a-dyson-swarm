#!/usr/bin/env python3
"""patch.py: SPHEREx spectra for every star in a patch of sky, and a first search of them for a cliff.

spectra.py reads a few bytes per star. For many stars that are close together it is cheaper to read each image once
and measure every star on it. This tool does that, unattended:

    python patch.py lists  --name kepler --ra 290.667 --dec 44.5 --radius 7.5   # star list (Gaia) and image list (IRSA)
    python patch.py run    --name kepler [--until 07:15]                         # read the images, measure, resumable
    python patch.py finish --name kepler                                         # one table sorted by star
    python patch.py search --name kepler                                         # cliff search, one row per star
    python patch.py night  --plan night.txt --until 07:15                        # all four, one patch after another

- Stars: Gaia DR3, red magnitude RP 10.5 to 14.2 (brighter stars overflow the detector, fainter ones are too noisy).
- Images: detectors 1 and 2 (0.75 to 1.65 micrometres), collections spherex_dr1 and spherex_qr3. From each image only
  the picture and its flags are read (about 25 of 62 MB), from IRSA's public mirror. Nothing is kept but the tables.
- Measurement: the same 5 x 5 pixel sums as spectra.py (checked there against the archive's own tool).
- While it runs it writes a line every ten minutes to patch_<name>.log (progress, machine load, heat, disk, power) and
  stops by itself when the deadline is reached, the disk is nearly full, or the battery is low.

Every step can be started again: images already read are skipped.
"""
import argparse, csv, glob, io, os, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
import spectra as S
from astropy import log as _alog

_alog.setLevel('ERROR')
HERE = os.path.dirname(os.path.abspath(__file__))
CAT = os.path.join(HERE, 'data_catalogs')
N, HALF, BLOCK = S.N, S.HALF, S.BLOCK
RP_RANGE = (10.5, 14.2)
READ = 26_500_000                 # bytes read at once: headers, picture and, nearly always, all of the flags
GAIA = 'https://gea.esac.esa.int/tap-server/tap/async'
ROW = np.dtype([('star', 'i4'), ('img', 'i4'), ('wave', 'f4'), ('f3', 'f4'), ('f5', 'f4'), ('f7', 'f4'), ('bkg', 'f4'), ('rms', 'f4'), ('x', 'i2'), ('y', 'i2'),
                ('dxc', 'i1'), ('dyc', 'i1'), ('peak', 'u1'), ('bad_core', 'u1'), ('bad_ap', 'u1'), ('nring', 'u1')])
_yy, _xx = np.mgrid[:2 * HALF + 1, :2 * HALF + 1]
RING = np.maximum(abs(_yy - HALF), abs(_xx - HALF)) > 4


def out_dir(name):
    d = os.path.join(HERE, 'out_patch_' + name)
    os.makedirs(os.path.join(d, 'chunks'), exist_ok=True)
    return d


def log(name, msg):
    line = '%s  %s' % (time.strftime('%Y-%m-%d %H:%M:%S'), msg)
    print(line, flush=True)
    with open(os.path.join(HERE, 'patch_%s.log' % name), 'a') as fh:
        fh.write(line + '\n')


# ---------------------------------------------------------------- lists

def curl(args, tries=3):
    for k in range(tries):
        p = subprocess.run(['curl', '-s'] + args, capture_output=True, text=True)
        if p.returncode == 0:
            return p.stdout
        time.sleep(5)
    raise IOError('curl failed: %s' % ' '.join(args)[:200])


def make_lists(name, ra, dec, radius):
    os.makedirs(CAT, exist_ok=True)
    stars = os.path.join(CAT, 'stars_%s.csv' % name)
    if not os.path.exists(stars):
        # the Gaia archive drops large anonymous jobs, so the list is fetched in slices of brightness
        cuts = [RP_RANGE[0], 12.4, 13.1, 13.6, 13.95, RP_RANGE[1]]
        parts = []
        for lo, hi in zip(cuts[:-1], cuts[1:]):
            q = ("SELECT source_id, ra, dec, pmra, pmdec, parallax, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, teff_gspphot, logg_gspphot, ruwe, phot_variable_flag "
                 "FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec), CIRCLE('ICRS',%.5f,%.5f,%.4f)) AND phot_rp_mean_mag >= %.2f AND phot_rp_mean_mag < %.2f" % (
                     ra, dec, radius, lo, hi))
            for attempt in range(3):
                head = curl(['-m', '60', '-D', '-', '-o', '/dev/null', GAIA, '--data-urlencode', 'REQUEST=doQuery', '--data-urlencode', 'LANG=ADQL', '--data-urlencode', 'FORMAT=csv',
                             '--data-urlencode', 'PHASE=RUN', '--data-urlencode', 'MAXREC=3000000', '--data-urlencode', 'QUERY=' + q])
                loc = [l.split(None, 1)[1].strip() for l in head.splitlines() if l.lower().startswith('location:')][0]
                for _ in range(360):
                    ph = curl(['-m', '30', loc + '/phase']).strip()
                    if ph in ('COMPLETED', 'ERROR', 'ABORTED'):
                        break
                    time.sleep(5)
                if ph == 'COMPLETED':
                    break
                time.sleep(20)
            if ph != 'COMPLETED':
                raise IOError('Gaia job ended as %s' % ph)
            txt = curl(['-m', '1800', '-L', loc + '/results/result'])
            if not txt.startswith('source_id'):
                raise IOError('Gaia answer not understood')
            parts.append(txt if not parts else txt.split('\n', 1)[1])
        open(stars, 'w').write(''.join(parts))
    for col in S.COLLECTIONS:
        p = os.path.join(CAT, 'images_%s_%s.csv' % (name, col))
        if not os.path.exists(p):
            txt = curl(['-m', '1800', '%s?COLLECTION=%s&POS=circle+%.5f+%.5f+%.4f&BAND=7.5e-7+1.6e-6&RESPONSEFORMAT=CSV&MAXREC=500000' % (S.SIA, col, ra, dec, radius)])
            if not txt.startswith('s_ra'):
                raise IOError('image search failed for %s' % col)
            open(p, 'w').write(txt)
    cat, imgs = load_catalogue(name), load_images(name)
    log(name, 'lists: %d stars, %d images (about %.0f GB to read)' % (len(cat['ra']), len(imgs), len(imgs) * 0.0252))


def load_catalogue(name):
    d = np.genfromtxt(os.path.join(CAT, 'stars_%s.csv' % name), delimiter=',', names=True, usecols=range(12), filling_values=np.nan, dtype=None, encoding=None)
    cat = {k: np.asarray(d[k]) for k in d.dtype.names}
    for k in ('pmra', 'pmdec'):
        cat[k] = np.nan_to_num(cat[k].astype(float))
    r, dd = np.radians(cat['ra']), np.radians(cat['dec'])
    cat['xyz'] = np.array([np.cos(dd) * np.cos(r), np.cos(dd) * np.sin(r), np.sin(dd)]).T
    return cat


def load_images(name):
    out = []
    for col in S.COLLECTIONS:
        for r in csv.DictReader(open(os.path.join(CAT, 'images_%s_%s.csv' % (name, col)))):
            det = int(r['energy_bandpassname'].split('-D')[1])
            if det in (1, 2):
                out.append({'key': r['access_url'].split('/ibe/data/spherex/', 1)[1], 'det': det, 'collection': col, 'obs_id': r['obs_id'], 'mjd': float(r['t_min']),
                            'ra': float(r['s_ra']), 'dec': float(r['s_dec'])})
    # an order that sweeps the patch in strips, so that parts of it are complete long before the whole is
    out.sort(key=lambda r: (round(r['dec'] / 3.0), r['ra'], r['mjd']))
    for i, r in enumerate(out):
        r['i'] = i
    return out


# ---------------------------------------------------------------- one image

def sky_header(h1):
    hw = fits.Header()
    for k in h1:
        if k and not k.endswith(('W', 'A')) and (k.startswith(('CRPIX', 'CRVAL', 'CDELT', 'CTYPE', 'CUNIT', 'PC', 'CD', 'LONPOLE', 'LATPOLE', 'RADESYS', 'A_', 'B_', 'AP_', 'BP_'))
                                                    or k in ('NAXIS', 'NAXIS1', 'NAXIS2')):
            hw[k] = h1[k]
    hw['WCSAXES'] = 2
    return hw


def read_planes(key):
    """Picture, flags, header and wavelength table of one image."""
    buf = S.fetch(key, 0, READ)
    h0, n0 = S.header_from(buf[:4 * BLOCK])
    h1, n1 = S.header_from(buf[n0:n0 + 60 * BLOCK])
    data0 = n0 + n1
    if (h1.get('BITPIX'), h1.get('NAXIS1'), h1.get('NAXIS2')) != (-32, N, N):
        raise IOError('unexpected image layout')
    fo = data0 + N * N * 4
    hf, nf = S.header_from(buf[fo:fo + 40 * BLOCK])
    if hf is None or hf.get('ZCMPTYPE') != 'RICE_1':
        raise IOError('unexpected flags layout')
    fend = fo + nf + (hf['NAXIS1'] * hf['NAXIS2'] + hf['PCOUNT'] + BLOCK - 1) // BLOCK * BLOCK
    if fend > len(buf):
        buf += S.fetch(key, len(buf), fend - len(buf))
    img = np.frombuffer(buf, '>f4', N * N, data0).reshape(N, N)
    with fits.open(io.BytesIO(buf[:n0] + buf[fo:fend])) as hd:
        flg = np.asarray(hd[1].data).astype(np.int32)
    t = fits.BinTableHDU.fromstring(S.fetch(key, -2 * BLOCK)).data
    tab = (np.asarray(t['X'][0], float), np.asarray(t['Y'][0], float), np.asarray(t['VALUES'][0], float))
    return img, flg, h1, tab, len(buf) + 2 * BLOCK


def lookup(tab, x, y):
    X, Y, V = tab
    fx, fy = x + 1.0, y + 1.0
    i = np.clip(np.searchsorted(X, fx) - 1, 0, len(X) - 2); j = np.clip(np.searchsorted(Y, fy) - 1, 0, len(Y) - 2)
    u = ((fx - X[i]) / (X[i + 1] - X[i]))[:, None]; v = ((fy - Y[j]) / (Y[j + 1] - Y[j]))[:, None]
    return (1 - u) * (1 - v) * V[j, i] + u * (1 - v) * V[j, i + 1] + (1 - u) * v * V[j + 1, i] + u * v * V[j + 1, i + 1]


def measure_all(img, flg, h1, tab, cat, rec):
    """Every catalogue star that falls on this image: the same sums as spectra.measure, for all stars at once."""
    w = WCS(sky_header(h1))
    mjd = float(h1.get('MJD-AVG', h1.get('MJD-OBS')))
    c0 = np.radians([float(h1['CRVAL1']), float(h1['CRVAL2'])])
    centre = np.array([np.cos(c0[1]) * np.cos(c0[0]), np.cos(c0[1]) * np.sin(c0[0]), np.sin(c0[1])])
    near = np.where(cat['xyz'] @ centre > np.cos(np.radians(2.7)))[0]
    if len(near) == 0:
        return np.zeros(0, ROW), mjd
    yr = (mjd - S.EPOCH_MJD) / 365.25
    dec = cat['dec'][near] + cat['pmdec'][near] * yr / 3.6e6
    ra = cat['ra'][near] + cat['pmra'][near] * yr / 3.6e6 / np.maximum(np.cos(np.radians(cat['dec'][near])), 1e-6)
    x, y = w.all_world2pix(ra, dec, 0, quiet=True)
    xi, yi = np.rint(x).astype(int), np.rint(y).astype(int)
    ok = np.isfinite(x) & np.isfinite(y) & (xi >= HALF) & (xi < N - HALF) & (yi >= HALF) & (yi < N - HALF)
    near, x, y, xi, yi, ra, dec = near[ok], x[ok], y[ok], xi[ok], yi[ok], ra[ok], dec[ok]
    n = len(near)
    if n == 0:
        return np.zeros(0, ROW), mjd
    off = np.arange(-HALF, HALF + 1)
    rows_, cols_ = yi[:, None, None] + off[None, :, None], xi[:, None, None] + off[None, None, :]
    st = img[rows_, cols_].astype(float)
    fl = flg[rows_, cols_]
    v, fv = st[:, RING], fl[:, RING]
    good = np.isfinite(v) & ((fv & (S.BAD | S.SOURCE)) == 0)
    few = good.sum(1) < 20
    if few.any():
        good[few] = (np.isfinite(v) & ((fv & S.BAD) == 0))[few]
    v = np.where(good, v, np.nan)
    with np.errstate(all='ignore'):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter('ignore')
            for _ in range(4):
                med = np.nanmedian(v, 1)
                s = 1.4826 * np.nanmedian(abs(v - med[:, None]), 1)
                out = abs(v - med[:, None]) >= 3 * np.maximum(s, 1e-9)[:, None]
                if not out.any():
                    break
                v[out] = np.nan
            bkg = np.nanmedian(v, 1)
            rms = 1.4826 * np.nanmedian(abs(v - bkg[:, None]), 1)
        nring = np.isfinite(v).sum(1)
        c = HALF
        sums = {}
        for h in (1, 2, 3):
            box = st[:, c - h:c + h + 1, c - h:c + h + 1]
            sums[h] = box.sum((1, 2)) - (2 * h + 1) ** 2 * bkg
        box = st[:, c - 2:c + 3, c - 2:c + 3] - bkg[:, None, None]
        tot = box.sum((1, 2))
        y5, x5 = np.mgrid[-2:3, -2:3]
        dxc = (box * x5).sum((1, 2)) / tot - (x - xi); dyc = (box * y5).sum((1, 2)) / tot - (y - yi)
        peak = box[:, 2, 2] / tot
        # size of a pixel on the sky at each star
        p = w.all_pix2world(np.concatenate([x - .5, x + .5, x, x]), np.concatenate([y, y, y - .5, y + .5]), 0)
        pr, pd = p[0].reshape(4, n), p[1].reshape(4, n)
        cd = np.cos(np.radians(dec))
        omega = abs((pr[1] - pr[0]) * cd * (pd[3] - pd[2]) - (pd[1] - pd[0]) * (pr[3] - pr[2]) * cd) * 3600.0 ** 2
        k = omega / 206264.806 ** 2 * 1e12
        wb = lookup(tab, x, y)
        r = np.zeros(n, ROW)
        r['star'], r['img'], r['wave'] = near, rec['i'], wb[:, 0]
        for h, name in ((1, 'f3'), (2, 'f5'), (3, 'f7')):
            r[name] = np.where(nring >= 20, sums[h] * k, np.nan)
        r['bkg'], r['rms'], r['x'], r['y'] = bkg, rms, xi, yi
        r['dxc'] = np.clip(np.nan_to_num(np.rint(dxc * 50)), -127, 127); r['dyc'] = np.clip(np.nan_to_num(np.rint(dyc * 50)), -127, 127)
        r['peak'] = np.clip(np.nan_to_num(np.rint(peak * 200)), 0, 255)
        r['bad_core'] = ((fl[:, c - 1:c + 2, c - 1:c + 2] & S.BAD) != 0).sum((1, 2))
        r['bad_ap'] = ((fl[:, c - 2:c + 3, c - 2:c + 3] & S.BAD) != 0).sum((1, 2))
        r['nring'] = np.clip(nring, 0, 255)
    return r, mjd


def one_image(rec, cat):
    img, flg, h1, tab, nbytes = read_planes(rec['key'])
    rows, mjd = measure_all(img, flg, h1, tab, cat, rec)
    return rows, mjd, nbytes


# ---------------------------------------------------------------- the run

def power():
    try:
        t = subprocess.run(['pmset', '-g', 'batt'], capture_output=True, text=True).stdout
        pct = int(t.split('%')[0].split()[-1])
        return pct, 'discharging' in t
    except Exception:
        return 100, False


def machine_line():
    try:
        p = subprocess.run([sys.executable, os.path.join(HERE, '..', 'flarestack', 'extra', 'machine_check.py')], capture_output=True, text=True, timeout=60)
        return p.stdout.strip().splitlines()[-1].split('  ', 1)[-1]
    except Exception as e:
        return 'machine check failed: %s' % e


def deadline_passed(until):
    if not until:
        return False
    now = time.localtime()
    h, m = [int(v) for v in until.split(':')]
    # the deadline is the next time the clock shows `until`; a run started in the evening ends in the morning
    start = getattr(deadline_passed, 'start', None)
    if start is None:
        start = deadline_passed.start = time.time()
        st = time.localtime(start)
        t = time.mktime((st.tm_year, st.tm_mon, st.tm_mday, h, m, 0, 0, 0, -1))
        deadline_passed.at = t if t > start else t + 86400
    return time.time() >= deadline_passed.at


def run(name, workers=3, until=None, limit=None):
    cat, imgs = load_catalogue(name), load_images(name)
    out = out_dir(name)
    done_path = os.path.join(out, 'done.txt')
    done = set(l.split()[0] for l in open(done_path)) if os.path.exists(done_path) else set()
    todo = [r for r in imgs if r['key'] not in done]
    if limit:
        todo = todo[:limit]
    log(name, 'run: %d stars, %d images, %d already read, %d to go, %d at a time' % (len(cat['ra']), len(imgs), len(done), len(todo), workers))
    t0 = last = time.time()
    checked = 0.0
    nbytes, nrows, nfail, buf, keys, stop = 0, 0, 0, [], [], None
    chunk_no = len(glob.glob(os.path.join(out, 'chunks', '*.npy')))

    def flush():
        nonlocal buf, keys, chunk_no
        if keys:
            np.save(os.path.join(out, 'chunks', 'c%05d.npy' % chunk_no), np.concatenate(buf) if buf else np.zeros(0, ROW))
            with open(done_path, 'a') as fh:
                fh.write(''.join('%s %d %.5f %d\n' % kk for kk in keys))
            chunk_no += 1; buf, keys = [], []

    def work(rec):
        try:
            return rec, one_image(rec, cat)
        except Exception as e:
            return rec, e
    it = iter(todo)
    with ThreadPoolExecutor(workers) as ex:
        pending = [ex.submit(work, r) for _, r in zip(range(workers * 2), it)]
        k = 0
        while pending:
            rec, res = pending.pop(0).result()
            k += 1
            if isinstance(res, Exception):
                nfail += 1
                log(name, 'image failed, will be tried again on the next start: %s (%s %s)' % (rec['key'].split('/')[-1], type(res).__name__, str(res)[:80]))
            else:
                rows, mjd, nb = res
                buf.append(rows); keys.append((rec['key'], rec['i'], mjd, len(rows))); nbytes += nb; nrows += len(rows)
            if len(keys) >= 60:
                flush()
            if time.time() - last > 600 or k == 5:
                last = time.time()
                rate = nbytes / 1e6 / (time.time() - t0)
                left = (len(todo) - k) * 25.2 / max(rate, 0.1) / 3600
                log(name, '%d of %d images, %.1f GB read, %.1f MB/s, %d measurements, %d failed, about %.1f h to go | %s' % (k, len(todo), nbytes / 1e9, rate, nrows, nfail, left,
                                                                                                                            machine_line()))
            if stop is None and time.time() - checked > 60:
                checked = time.time()
                pct, dis = power()
                free = os.statvfs(HERE).f_bavail * os.statvfs(HERE).f_frsize / 1e9
                if deadline_passed(until):
                    stop = 'deadline reached'
                elif dis and pct <= 15:
                    stop = 'battery at %d%%' % pct
                elif free < 8:
                    stop = 'disk nearly full (%.0f GB free)' % free
                if stop:
                    log(name, 'stopping: %s; letting the images in hand finish' % stop)
            if stop is None:
                nxt = next(it, None)
                if nxt is not None:
                    pending.append(ex.submit(work, nxt))
    flush()
    log(name, 'run ended (%s): %d images read now, %.1f GB, %d measurements, %d failed, %.1f h' % (stop or 'all images read', k - nfail, nbytes / 1e9, nrows, nfail,
                                                                                               (time.time() - t0) / 3600))
    return stop


def finish(name):
    out = out_dir(name)
    parts = [np.load(p) for p in sorted(glob.glob(os.path.join(out, 'chunks', '*.npy')))]
    if not parts:
        log(name, 'finish: nothing to do'); return
    rows = np.concatenate(parts); del parts
    rows = rows[np.argsort(rows['star'], kind='stable')]
    np.save(os.path.join(out, 'rows.npy'), rows)
    imgs = load_images(name)
    mjd = np.full(len(imgs), np.nan)
    for l in open(os.path.join(out, 'done.txt')):
        v = l.split(); mjd[int(v[1])] = float(v[2])
    np.save(os.path.join(out, 'images.npy'), np.array([(r['det'], mjd[r['i']]) for r in imgs], dtype=[('det', 'i1'), ('mjd', 'f8')]))
    log(name, 'finish: %d measurements of %d stars from %d images, %.2f GB table' % (len(rows), len(np.unique(rows['star'])), int(np.isfinite(mjd).sum()), rows.nbytes / 1e9))


# ---------------------------------------------------------------- first search

SFIELDS = ['source_id', 'ra', 'dec', 'rp', 'g', 'bp', 'teff', 'logg', 'images', 'median_mjy', 'scatter_pct', 'join_pct', 'join_err_pct', 'best_cut_um', 'best_cliff_pct',
           'best_err_pct', 'best_z', 'si200_pct', 'si200_err_pct', 'cliff_087', 'cliff_095', 'cliff_100', 'cliff_125', 'cliff_140', 'f7_over_f5', 'bkg_rms_ujy', 'visits',
           'd1_change_pct', 'colour_change_pct', 'colour_change_err']
_G = {}


def _init(name):
    import step, visits
    out = out_dir(name)
    _G['rows'] = np.load(os.path.join(out, 'rows.npy'), mmap_mode='r')
    _G['img'] = np.load(os.path.join(out, 'images.npy'))
    _G['step'], _G['visits'] = step, visits


def _star(args):
    star, a, b = args
    step, vis = _G['step'], _G['visits']
    r = _G['rows'][a:b]
    det, mjd = _G['img']['det'][r['img']], _G['img']['mjd'][r['img']]
    w, f = r['wave'].astype(float), r['f5'].astype(float)
    k = np.isfinite(f) & (f > 0) & (r['bad_core'] == 0) & (w >= step.RANGE[0]) & (w <= step.RANGE[1])
    if k.sum() < 40 or (det[k] == 1).sum() < 15 or (det[k] == 2).sum() < 15:
        return None
    med = float(np.median(f[k]))
    if not (3e3 <= med <= 140e3):
        return None
    w, f, d, t = w[k], f[k], det[k].astype(float), mjd[k]
    try:
        o = step.fit(w, f, d)
        s = step.scan(w, f, d)
        q = step.silicon_fit(w, f, d, 200)
    except Exception:
        return None
    free = (s[:, 0] < step.JOIN_ZONE[0]) | (s[:, 0] > step.JOIN_ZONE[1])
    z = np.where(free, s[:, 1] / s[:, 2], -np.inf)
    i = int(np.argmax(z))
    at = lambda c: round(100 * float(s[int(np.argmin(abs(s[:, 0] - c))), 1]), 2)
    # changes between visits, as in visits.py
    res = f / o['base'] / (1 + o['join'] * (d == 2)) - 1
    lab = vis.visits(t)
    lev = {}
    for v in np.unique(lab):
        for dd in (1, 2):
            kk = (lab == v) & (d == dd) & o['keep']
            if kk.sum() >= vis.MIN:
                lev[(v, dd)] = (np.median(res[kk]), 1.2533 * np.std(res[kk]) / np.sqrt(kk.sum()))
    vs = sorted(v for v in set(v for v, _ in lev) if (v, 1) in lev and (v, 2) in lev)
    c1 = cc = ce = float('nan')
    if len(vs) >= 2:
        best = None
        for a_, b_ in zip(vs[:-1], vs[1:]):
            x1 = lev[(b_, 1)][0] - lev[(a_, 1)][0]; x2 = lev[(b_, 2)][0] - lev[(a_, 2)][0]
            e = float(np.sqrt(lev[(b_, 1)][1] ** 2 + lev[(a_, 1)][1] ** 2 + lev[(b_, 2)][1] ** 2 + lev[(a_, 2)][1] ** 2))
            if best is None or abs(x1 - x2) / e > best[3]:
                best = (x1, x1 - x2, e, abs(x1 - x2) / e)
        c1, cc, ce = 100 * best[0], 100 * best[1], 100 * best[2]
    f7 = r['f7'][k].astype(float)
    return (star, int(k.sum()), round(med / 1e3, 3), round(100 * o['rms'], 2), round(100 * o['join'], 2), round(100 * o['join_err'], 2), float(s[i, 0]), round(100 * float(s[i, 1]), 2),
            round(100 * float(s[i, 2]), 2), round(float(z[i]), 2), round(100 * q['cliff'], 2), round(100 * q['cliff_err'], 2), at(0.87), at(0.95), at(1.00), at(1.25), at(1.40),
            round(float(np.nanmedian(f7 / f[...])), 3), round(float(np.median(r['rms'][k])) * 889.0, 1), len(vs), round(c1, 2), round(cc, 2), round(ce, 2))


def search(name, procs=6):
    from multiprocessing import Pool
    out = out_dir(name)
    cat = load_catalogue(name)
    rows = np.load(os.path.join(out, 'rows.npy'), mmap_mode='r')
    stars, first = np.unique(rows['star'], return_index=True)
    last = np.append(first[1:], len(rows))
    jobs = [(int(s), int(a), int(b)) for s, a, b in zip(stars, first, last) if b - a >= 40]
    log(name, 'search: %d stars with 40 or more measurements, of %d' % (len(jobs), len(stars)))
    t0 = time.time()
    with Pool(procs, initializer=_init, initargs=(name,)) as pool:
        res = [r for r in pool.imap_unordered(_star, jobs, chunksize=200) if r is not None]
    if not res:
        log(name, 'search: no star has enough measurements yet'); return
    res.sort(key=lambda r: -r[9])
    with open(os.path.join(out, 'search.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(SFIELDS)
        for r in res:
            i = r[0]
            w.writerow([cat['source_id'][i], round(float(cat['ra'][i]), 6), round(float(cat['dec'][i]), 6), round(float(cat['phot_rp_mean_mag'][i]), 3),
                        round(float(cat['phot_g_mean_mag'][i]), 3), round(float(cat['phot_bp_mean_mag'][i]), 3), cat['teff_gspphot'][i], cat['logg_gspphot'][i]] + list(r[1:]))
    z = np.array([r[9] for r in res])
    log(name, 'search done in %.0f min: %d stars searched. Score of the strongest cliff: median %.1f, 99%% of stars below %.1f, highest %.1f; %d above 6, %d above 8' % (
        (time.time() - t0) / 60, len(res), np.median(z), np.percentile(z, 99), z.max(), (z > 6).sum(), (z > 8).sum()))


def night(plan, until, workers):
    names = []
    for line in open(plan):
        v = line.split('#')[0].split()
        if len(v) >= 4:
            names.append((v[0], float(v[1]), float(v[2]), float(v[3])))
    for name, ra, dec, radius in names:
        try:
            make_lists(name, ra, dec, radius)
            stop = run(name, workers, until)
            finish(name)
            search(name)
        except Exception as e:
            log(name, 'FAILED: %s %s' % (type(e).__name__, e)); stop = None
        if stop:
            break
    log(names[0][0], 'night plan ended')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('lists'); p.add_argument('--name', required=True); p.add_argument('--ra', type=float, required=True); p.add_argument('--dec', type=float, required=True)
    p.add_argument('--radius', type=float, required=True)
    p = sub.add_parser('run'); p.add_argument('--name', required=True); p.add_argument('--workers', type=int, default=3); p.add_argument('--until'); p.add_argument('--limit', type=int)
    p = sub.add_parser('finish'); p.add_argument('--name', required=True)
    p = sub.add_parser('search'); p.add_argument('--name', required=True); p.add_argument('--procs', type=int, default=6)
    p = sub.add_parser('night'); p.add_argument('--plan', required=True); p.add_argument('--until'); p.add_argument('--workers', type=int, default=3)
    a = ap.parse_args()
    if a.cmd == 'lists':
        make_lists(a.name, a.ra, a.dec, a.radius)
    elif a.cmd == 'run':
        run(a.name, a.workers, a.until, a.limit)
    elif a.cmd == 'finish':
        finish(a.name)
    elif a.cmd == 'search':
        search(a.name, a.procs)
    else:
        night(a.plan, a.until, a.workers)


if __name__ == '__main__':
    main()
