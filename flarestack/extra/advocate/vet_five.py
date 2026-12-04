"""Round 1, point 6: a first look at the five TESS stars above the final pass mark with 9 or 10 flares. Saved stacks only."""
import os, sys, csv, numpy as np
from scipy.stats import spearmanr
FS = os.getcwd(); sys.path[:0] = [FS, os.path.join(FS, 'extra')]
import flarestack as fs, review_checks as rc
rows = {r['id']: r for r in csv.DictReader(open('out_v3/stage2_repaired.csv'))}
for sid in ('157835109', '450060052', '78055893', '250602194', '404012623', '176980970'):
    z, meta, rec = rc.load('tess', 'out_v3', sid)
    r = rows[sid]; end, rot = float(r['end_long_h']), float(r['rot_h'])
    t = fs.lags(fs.WINDOWS['long']) + 0.5 * fs.BW_H
    R, N = z['long_resid'].astype(float) * 1e6, fs.unpack(z['long_null']) * 1e6
    ed = z['long_ed_s'].astype(float)
    def lev(X, a, b):
        m = (t > a) & (t <= b)
        return np.nanmean(X[..., m], axis=-1)
    def stack(a, b, keep=None):
        k = np.ones(len(R), bool) if keep is None else keep
        v = np.nanmean(lev(R[k], a, b)); n = k.sum()
        s = np.nanstd(lev(N, a, b), axis=0) if N.ndim == 3 else np.nan
        e = np.nanmean(s) / np.sqrt(n) if N.ndim == 3 else np.nan
        return v, e
    # noise of one flare over a stretch, from the flare-free curves (N: sets x flares x time, or flares x time)
    def one(a, b):
        L = lev(N, a, b)
        return float(np.nanstd(L))
    a0 = 2.0 if end <= 6 else 3.0
    print('== TIC %s: score %.2f, %d flares, step %s ppm until %.1f h; turn %.1f h (half %.1f); flare energies (s) %s' % (sid, float(r['z_long']), len(R), r['step_long_ppm'], end, rot, rot / 2, np.round(np.sort(ed)).astype(int).tolist()))
    hrs = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12)]
    print('   hour by hour (ppm): ' + ', '.join('%d-%d: %+.0f' % (a, b, np.nanmean(lev(R, a, b))) for a, b in hrs) + '   (one hour, all flares: +- %.0f)' % (one(4, 5) / np.sqrt(len(R))))
    x = lev(R, a0, end); s1 = one(a0, end)
    big = ed >= np.median(ed)
    print('   step hours %.0f to %.1f h: mean %+.0f +- %.0f; flares above zero %d of %d; scatter among flares %.0f against noise %.0f; chi-square for one level %.1f (%d flares)'
          % (a0, end, np.nanmean(x), s1 / np.sqrt(len(x)), (x > 0).sum(), len(x), np.nanstd(x, ddof=1), s1, np.nansum(((x - np.nanmean(x)) / s1) ** 2), len(x)))
    rho, p = spearmanr(ed, x, nan_policy='omit')
    print('   bigger half %+.0f +- %.0f, smaller half %+.0f +- %.0f (energy ratio of the halves %.1f); rank correlation with energy %+.2f (chance %.2f)'
          % (np.nanmean(x[big]), s1 / np.sqrt(big.sum()), np.nanmean(x[~big]), s1 / np.sqrt((~big).sum()), np.median(ed[big]) / np.median(ed[~big]), rho, p))
    h1, h2 = lev(R, a0, (a0 + end) / 2), lev(R, (a0 + end) / 2, end)
    after = lev(R, end, min(end + 3, 12)) if end < 11.5 else None
    print('   first half of the step %+.0f, second half %+.0f%s' % (np.nanmean(h1), np.nanmean(h2), '' if after is None else '; the hours after it (to %.1f h) %+.0f +- %.0f' % (min(end + 3, 12), np.nanmean(after), one(end, min(end + 3, 12)) / np.sqrt(len(R)))))
