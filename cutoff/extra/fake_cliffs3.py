#!/usr/bin/env python3
"""fake_cliffs3.py: what would the search of search3.py have found? Hide a known share of light in real stars and judge them again.

    python extra/fake_cliffs3.py kepler

Needs the files written by `search3.py <name> scan` and `judge`. Takes 3,000 of the judged stars at random. In each,
for several cutoffs and depths, the brightness bluer than the cutoff is lowered by that share in every image, the
star is fitted again at the cutoff and its two neighbours, and scored against its colour group exactly as in the
search. A fake cliff counts as found if that score clears the bar: the highest score any real star reached, plus
half a point, and at least 5.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search2, search3

CUTS = (0.90, 0.98, 1.20, 1.30, 1.45)
DEPTHS = (0.05, 0.08, 0.10, 0.15, 0.20)
_R = {}


def init(name):
    search2.init(name)
    z = np.load(os.path.join(P.out_dir(name), 'search3_groups.npz'))
    _R.update({k: z[k] for k in z.files})


def star(args):
    s_, a, b, g = args
    G = search2._G; step = G['step']
    r = G['rows'][a:b]
    det = G['img']['det'][r['img']]
    k, _ = search2.clean(r, det)
    w, f, d = r['wave'][k].astype(float), r['f5'][k].astype(float), det[k].astype(float)
    out = np.zeros((len(DEPTHS), len(CUTS)), bool)
    for ic, c in enumerate(CUTS):
        j0 = int(np.argmin(abs(search3.GRID - c)))
        for idp, dp in enumerate(DEPTHS):
            fi = f * np.where(w < c, 1 - dp, 1.0)
            zz = []
            for j in (j0 - 1, j0, j0 + 1):
                cc = search3.GRID[j]
                if ((w >= cc - search3.LOCAL) & (w < cc)).sum() < search3.NEED or ((w >= cc) & (w < cc + search3.LOCAL)).sum() < search3.NEED or not np.isfinite(_R['mid'][g, j]):
                    zz = None; break
                try:
                    q = step.fit(w, fi, d, cc)
                except Exception:
                    zz = None; break
                if not (np.isfinite(q['cliff']) and q['cliff_err'] > 0):
                    zz = None; break
                zz.append((100 * q['cliff'] - _R['mid'][g, j]) / np.hypot(100 * q['cliff_err'], _R['inner'][g, j]))
            zb = [float(b_) for (lo, up), b_ in zip(_R['zones'], _R['zone_bar']) if lo - 1e-9 <= c < up - 1e-9]
            out[idp, ic] = zz is not None and np.median(zz) >= (zb[0] if zb else float(_R['bar']))
    return s_, out


def main():
    from multiprocessing import Pool
    name = sys.argv[1]
    out = P.out_dir(name)
    ref = np.load(os.path.join(out, 'search3_groups.npz'))
    rows = np.load(os.path.join(out, 'rows.npy'), mmap_mode='r')
    rng = np.random.default_rng(7)
    pick = rng.choice(len(ref['judged_star']), min(3000, len(ref['judged_star'])), replace=False)
    jobs = []
    for o in pick:
        s_ = int(ref['judged_star'][o])
        jobs.append((s_, int(np.searchsorted(rows['star'], s_)), int(np.searchsorted(rows['star'], s_, side='right')), int(ref['judged_group'][o])))
    with Pool(6, initializer=init, initargs=(name,)) as pool:
        res = list(pool.imap_unordered(star, jobs, chunksize=50))
    mjy = dict(zip(ref['judged_star'].tolist(), ref['judged_mjy'].tolist()))
    found = np.array([r[1] for r in res]); bright = np.array([mjy[r[0]] >= 20 for r in res])
    print('%d real stars; bar to clear in each zone of cutoffs: %s' % (len(res), ', '.join('%.2f to %.2f um: %.1f' % (z_[0], z_[1], b_) for z_, b_ in zip(ref['zones'], ref['zone_bar']))))
    for lab, m in (('all stars', np.ones(len(res), bool)), ('stars of 20 mJy and more', bright), ('stars fainter than 20 mJy', ~bright)):
        print('\nshare of %s (%d) in which a sharp fake cliff is found, by cutoff (columns) and share of light hidden (rows)' % (lab, m.sum()))
        print('   hidden   ' + '  '.join('%.2f um' % c for c in CUTS))
        for idp, dp in enumerate(DEPTHS):
            print('   %3.0f%%     ' % (100 * dp) + '  '.join('%5.0f%% ' % (100 * found[m, idp, ic].mean()) for ic in range(len(CUTS))))


if __name__ == '__main__':
    main()
