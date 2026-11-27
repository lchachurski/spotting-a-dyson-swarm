"""Pilot: a steadier per-flare measure. Around each big flare a smooth curve (parabola) is fitted to the hours
before it and to the late hours after it, as delivered, with no rotation removal. Reported: brightness above
that curve in the flagged hours, and in the 3 hours after them.

    python local_baseline.py <flarestack folder> <download folder>
"""
import glob, os, re, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
import flarestack as fs, afterglow as ag, vet
from astropy.io import fits
cache, out_dir = sys.argv[2], os.path.join(sys.argv[1], 'out_v2')
PRE, LATE = (-5.0, -0.4), (6.5, 10.0)

def qlp(path, col='SAP_FLUX'):
    with fits.open(path, memmap=False) as h:
        d = h[1].data
        t, f, q = np.asarray(d['TIME'], float), np.asarray(d[col], float), np.asarray(d['QUALITY'])
    ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
    return t[ok], f[ok] / np.median(f[ok])

def cat(parts):
    t, f = np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts]); o = np.argsort(t)
    return t[o], f[o]

def one(t, f, good, tp, a_end, H):
    h = 24 * (t - tp)
    base = good & (((h > PRE[0]) & (h < PRE[1])) | ((h > LATE[0]) & (h < LATE[1])))
    A, B = good & (h > a_end) & (h <= H), good & (h > H + 0.5) & (h <= H + 3.5)
    if (base & (h < 0)).sum() < 15 or (base & (h > 0)).sum() < 15 or A.sum() < 8 or B.sum() < 8:
        return np.nan, np.nan
    c = np.polyfit(h[base], f[base], 2)
    return float(np.mean(f[A] - np.polyval(c, h[A]))), float(np.mean(f[B] - np.polyval(c, h[B])))

def group(name, t, f, tps, ends, H, good):
    r = np.array([one(t, f, good, tp, max(1.0, 24 * (te - tp) + 0.35), H) for tp, te in zip(tps, ends)]).reshape(-1, 2)
    ok = np.isfinite(r[:, 0])
    rng = np.random.default_rng(3)
    rn = np.array([one(t, f, good, x, 1.0, H) for x in rng.uniform(t[0] + 0.3, t[-1] - 0.5, 4000)])
    s1 = np.nanstd(rn[:, 0]); n = int(ok.sum())
    print('      random moments: %d usable, mean %+.0f ppm, median %+.0f ppm, spread %.0f ppm' % (np.isfinite(rn[:, 0]).sum(), 1e6 * np.nanmean(rn[:, 0]), 1e6 * np.nanmedian(rn[:, 0]), 1e6 * s1))
    if n == 0:
        return print('   %-34s none usable of %d' % (name, len(tps)))
    se = r[ok, 0].std(ddof=1) / np.sqrt(n) if n > 1 else np.nan
    print('   %-34s %2d usable of %2d: flagged hours %+6.0f ppm (+- %4.0f from their scatter, +- %4.0f from random moments), hours after %+6.0f ppm | each: %s' % (
        name, n, len(tps), 1e6 * r[ok, 0].mean(), 1e6 * se, 1e6 * s1 / np.sqrt(n), 1e6 * r[ok, 1].mean(), ' '.join('%+.0f' % (1e6 * x) for x in r[ok, 0])))

for tic in ('176980970', '270491761', '159510452'):
    mission, w, H, step_ppm, said, score = vet.flagged(out_dir, tic)
    z = np.load(os.path.join(out_dir, 'tess_%d.npz' % int(tic)))
    ed_min = float(z[w + '_ed_s'].min())
    print('\nTIC %s: the search found a step of %+d ppm to %.1f h' % (tic, step_ppm, H))
    two = sorted(glob.glob(os.path.join(cache, 'tess*-%016d-*_lc.fits' % int(tic))))
    t, f = cat([fs.read_lc(p, 'tess') for p in two]); S = fs.prepare(t, f, 'tess')
    group('2-minute data, the search\'s flares', t, f, z[w + '_tpeak'], z[w + '_tend'], H, S['good'])
    small = S['fl'][S['fl'][:, 4] < ed_min]
    group('2-minute data, smaller flares', t, f, small[:, 1], small[:, 2], H, S['good'])
    used = {int(re.search(r'-s(\d{4})-', p).group(1)) for p in two}
    sets = {'TESS-SPOC, new sectors': [fs.read_lc(p, 'tess') for p in sorted(glob.glob(os.path.join(cache, 'hlsp_tess-spoc_tess_phot_%016d-s*_lc.fits' % int(tic))))
                                        if int(re.search(r'-s(\d{4})_', p).group(1)) not in used and int(re.search(r'-s(\d{4})_', p).group(1)) >= 27],
            'QLP raw, new sectors': [qlp(p) for p in sorted(glob.glob(os.path.join(cache, 'hlsp_qlp_tess_ffi_s*-%016d_tess_v0?_llc.fits' % int(tic))))
                                     if int(re.search(r'_s(\d{4})-', p).group(1)) not in used and int(re.search(r'_s(\d{4})-', p).group(1)) >= 27]}
    for name, parts in sets.items():
        if not parts:
            continue
        t, f = cat(parts); S = fs.prepare(t, f, 'tess'); fl = S['fl']
        big = fl[:, 4] >= ed_min
        group(name + ', big flares', t, f, fl[big, 1], fl[big, 2], H, S['good'])
        group(name + ', smaller flares', t, f, fl[~big, 1], fl[~big, 2], H, S['good'])
