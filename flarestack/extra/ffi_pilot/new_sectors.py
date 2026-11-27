"""Pilot: do the flagged stars show their extra light after big flares in sectors the search never saw?
Same measure as extra/skipped_flares.py: mean brightness from the end of the flare to the step's end H,
minus the mean of the 3 hours after H, straight from the detrended curve."""
import glob, json, os, re, sys
import numpy as np
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, os.path.join(sys.argv[1], 'extra'))
import flarestack as fs, afterglow as ag, vet
cache, out_dir = sys.argv[2], os.path.join(sys.argv[1], 'out_v2')
AFTER = 3.0
for tic in ('176980970', '270491761', '159510452'):
    mission, w, H, step_ppm, said, score = vet.flagged(out_dir, tic)
    z = np.load(os.path.join(out_dir, 'tess_%d.npz' % int(tic)))
    ed_min, a0 = float(z[w + '_ed_s'].min()), float(np.median(24 * (z[w + '_tend'] - z[w + '_tpeak']))) + ag.SETTLE
    amp_min = float(z[w + '_amp'].min())
    print('\nTIC %s: step of %d ppm to %.1f h (window %s, score %.2f). Big flare = energy of %.0f s or more (the smallest of the %d the search averaged; their heights %.1f%% to %.1f%%)' % (
        tic, step_ppm, H, w, score, ed_min, len(z[w + '_ed_s']), 100 * amp_min, 100 * z[w + '_amp'].max()))
    by = {}
    for p in sorted(glob.glob(os.path.join(cache, 'hlsp_tess-spoc_tess_phot_%016d-s*_lc.fits' % int(tic)))):
        t, f = fs.read_lc(p, 'tess')
        by.setdefault(round(np.median(np.diff(t)) * 864) * 100, []).append((int(re.search(r'-s(\d{4})_', p).group(1)), t, f))
    for cad, lst in sorted(by.items()):
        t, f = np.concatenate([x[1] for x in lst]), np.concatenate([x[2] for x in lst])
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
        print('  sectors %s, every %d s, %.0f days: %d flares found, %d big, bin %.0f min, noise of one flare %.0f ppm (random moments: mean %+.0f ppm)' % (
            [x[0] for x in lst], cad, sum(t[b - 1] - t[a] for a, b in Sd['cks']), len(fl), len(big), 60 * fs.BW_H, 1e6 * s1, 1e6 * np.nanmean(dn)))
        for name, m in (('big flares', np.isin(np.arange(len(fl)), big)), ('smaller flares', ~np.isin(np.arange(len(fl)), big))):
            v = d[m & np.isfinite(d)]
            if len(v):
                print('     %-15s %2d usable of %2d: %+6.0f ppm, +- %4.0f from the noise%s   [each: %s]' % (name, len(v), int(m.sum()), 1e6 * v.mean(), 1e6 * s1 / np.sqrt(len(v)),
                      (', +- %4.0f from their own scatter' % (1e6 * np.std(v, ddof=1) / np.sqrt(len(v)))) if len(v) > 1 else '', ' '.join('%+.0f' % (1e6 * x) for x in v)))
            else:
                print('     %-15s none usable of %d' % (name, int(m.sum())))
        for i in big:
            print('        big flare at day %.2f: height %.1f%%, energy %.0f s, lasts %.0f min, measure %s' % (fl[i, 1], 100 * fl[i, 3], fl[i, 4], 1440 * (fl[i, 2] - fl[i, 0]), 'not usable' if not np.isfinite(d[i]) else '%+.0f ppm' % (1e6 * d[i])))
