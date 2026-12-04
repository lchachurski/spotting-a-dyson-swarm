"""Across the whole sample: do fitted step ends sit next to half a turn of their star more often than ends that
have nothing to do with the turn would? Saved tables only. Null: the same ends dealt out again among the same stars."""
import csv, sys, numpy as np
rng = np.random.default_rng(11)
def f(x):
    try: return float(x)
    except Exception: return np.nan
def nearest(end, rot, ks):
    return np.min(np.abs(end[:, None] - rot[:, None] * ks[None, :] / 2), axis=1)
for mission, d, table in (('TESS', 'out_v3', 'stage2.csv'), ('Kepler', 'out_kepler', 'stage2.csv')):
    rows = list(csv.DictReader(open('%s/%s' % (d, table))))
    z, end, rot, n = (np.array([f(r[c]) for r in rows]) for c in ('z_long', 'end_long_h', 'rot_h', 'n_long'))
    ok = np.isfinite(z) & np.isfinite(end) & (rot > 0) & (n >= 12)
    print('== %s, first version, long window: %d stars with 12+ flares, a measured turn and a fitted end' % (mission, ok.sum()))
    for label, ks in (('odd half turns (0.5, 1.5, 2.5 turns)', np.array([1., 3., 5.])), ('whole turns (1, 2, 3)', np.array([2., 4., 6.]))):
        for zmin in (0, 3, 4, 5, 6):
            # a star can match only if one of the marks lies inside the range of end times tried
            marks = rot[:, None] * ks[None, :] / 2
            can = ok & (z >= zmin) & ((marks >= 2.5) & (marks <= 10.5)).any(axis=1)
            if can.sum() < 5:
                continue
            e, r = end[can], rot[can]
            for tol in (0.25, 0.5):
                obs = int((nearest(e, r, ks) <= tol + 1e-9).sum())
                sims = np.array([(nearest(rng.permutation(e), r, ks) <= tol + 1e-9).sum() for _ in range(4000)])
                print('   %-38s score >= %d: %4d stars that could match; end within %.2f h of a mark: %3d; expected if unrelated %5.1f +- %.1f; chance of this many or more %.3f'
                      % (label, zmin, can.sum(), tol, obs, sims.mean(), sims.std(), (sims >= obs).mean()))
