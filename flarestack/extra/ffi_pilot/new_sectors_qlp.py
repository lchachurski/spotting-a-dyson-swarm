"""Pilot: the new sectors again, from the other set of full-frame light curves (QLP), to see whether the
answer depends on the processing. Same measure as new_sectors.py."""
import glob, os, re, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
import flarestack as fs, afterglow as ag, vet
from astropy.io import fits
cache, out_dir = sys.argv[2], os.path.join(sys.argv[1], 'out_v2')
AFTER = 3.0

def read_qlp(path, col):
    with fits.open(path, memmap=False) as h:
        d = h[1].data
        if col not in d.columns.names:
            return None
        t, f, q = np.asarray(d['TIME'], float), np.asarray(d[col], float), np.asarray(d['QUALITY'])
    ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
    return t[ok], f[ok] / np.median(f[ok])

first = True
for tic in ('270491761', '159510452'):
    mission, w, H, step_ppm, said, score = vet.flagged(out_dir, tic)
    z = np.load(os.path.join(out_dir, 'tess_%d.npz' % int(tic)))
    ed_min, a0 = float(z[w + '_ed_s'].min()), float(np.median(24 * (z[w + '_tend'] - z[w + '_tpeak']))) + ag.SETTLE
    files = sorted(glob.glob(os.path.join(cache, 'hlsp_qlp_tess_ffi_s*-%016d_tess_v0?_llc.fits' % int(tic))))
    files = [p for p in files if int(re.search(r'_s(\d{4})-', p).group(1)) >= 56]            # the 200-second sectors
    if first:
        with fits.open(files[0]) as h:
            print('QLP columns:', h[1].data.columns.names)
        first = False
    print('\nTIC %s: step %d ppm to %.1f h; big = energy of %.0f s or more; QLP sectors %s' % (tic, step_ppm, H, ed_min, [int(re.search(r'_s(\d{4})-', p).group(1)) for p in files]))
    for col in ('SAP_FLUX', 'SYS_RM_FLUX', 'KSPSAP_FLUX', 'DET_FLUX'):
        parts = [read_qlp(p, col) for p in files]
        if any(x is None for x in parts):
            continue
        t, f = np.concatenate([x[0] for x in parts]), np.concatenate([x[1] for x in parts])
        o = np.argsort(t); t, f = t[o], f[o]
        Sd = fs.prepare(t, f, 'tess'); fs.set_bin(Sd['dt'])
        Y, grid = fs.binned(Sd, Sd['f']); fl = Sd['fl']
        nb = lambda h: int(round(h / fs.BW_H))
        big = np.where(fl[:, 4] >= ed_min)[0]
        pk, eb = fs.to_bins(grid, fl[:, 1]), fs.to_bins(grid, fl[:, 2] + 10 / 1440)
        def stat(p, e):
            if p < 0 or e < 0:
                return np.nan
            i0, i1, i2 = max(p + nb(a0), e + 1), p + nb(H), p + nb(H + AFTER)
            if i2 >= len(Y) or i1 - i0 < 3:
                return np.nan
            A, B = Y[i0:i1 + 1], Y[i1 + 1:i2 + 1]
            if np.isfinite(A).mean() < 0.5 or np.isfinite(B).mean() < 0.5:
                return np.nan
            return float(np.nanmean(A) - np.nanmean(B))
        alone = lambda i: not np.any((fl[big[big != i], 0] > fl[i, 0] - 3 / 24) & (fl[big[big != i], 0] < fl[i, 1] + (H + AFTER) / 24))
        d = np.array([stat(pk[i], eb[i]) if alone(i) else np.nan for i in range(len(fl))])
        rng = np.random.default_rng(11)
        dn = np.array([stat(p, p + 4) for p in rng.integers(0, len(Y), 20000)]); s1 = float(np.nanstd(dn))
        isb = np.isin(np.arange(len(fl)), big)
        vb, vs = d[isb & np.isfinite(d)], d[~isb & np.isfinite(d)]
        print('  %-12s %6d points, rotation %.3f d, mode %s, %2d flares, %2d big | big: %d usable, mean %+6.0f +- %4.0f ppm | smaller: %d usable, mean %+6.0f +- %4.0f | noise of one flare %4.0f' % (
            col, len(t), Sd['P'], Sd['mode'], len(fl), len(big), len(vb), 1e6 * vb.mean() if len(vb) else np.nan, 1e6 * s1 / np.sqrt(max(1, len(vb))),
            len(vs), 1e6 * vs.mean() if len(vs) else np.nan, 1e6 * s1 / np.sqrt(max(1, len(vs))), 1e6 * s1))
        print('       big flares: ' + '; '.join('day %.2f %.1f%% %s' % (fl[i, 1], 100 * fl[i, 3], 'unusable' if not np.isfinite(d[i]) else '%+.0f' % (1e6 * d[i])) for i in big))
