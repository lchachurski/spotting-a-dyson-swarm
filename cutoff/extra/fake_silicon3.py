#!/usr/bin/env python3
"""fake_silicon3.py: would the search of search3.py find an edge shaped like real silicon?

    python extra/fake_silicon3.py kepler

As fake_cliffs3.py, but the light is taken away the way a silicon sheet absorbs it (step.silicon): fully bluer than
about 0.9 micrometres, fading out towards 1.1 for a sheet 0.2 mm thick. The search only knows sharp cliffs, and it
leaves out cutoffs from 1.04 to 1.15 micrometres, so it can only catch the part of the fade bluer than 1.04.
A fake edge counts as found if the star's score at any trial cutoff from 0.93 to 1.03 clears the bar of that zone.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search2, search3

DEPTHS = (0.10, 0.15, 0.20, 0.30, 0.40)
THICK = (200, 20)                       # micrometres
J = [j for j, c in enumerate(search3.GRID) if 0.925 <= c <= 1.035]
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
    bar = float(_R['zone_bar'][1])
    out = np.zeros((len(THICK), len(DEPTHS)), bool)
    for it, th in enumerate(THICK):
        shape = step.silicon(w, th) / step.silicon(0.76, th)
        for idp, dp in enumerate(DEPTHS):
            fi = f * (1 - dp * shape)
            z = np.full(len(search3.GRID), np.nan)
            for j in J:
                cc = search3.GRID[j]
                if ((w >= cc - search3.LOCAL) & (w < cc)).sum() < search3.NEED or ((w >= cc) & (w < cc + search3.LOCAL)).sum() < search3.NEED or not np.isfinite(_R['mid'][g, j]):
                    continue
                try:
                    q = step.fit(w, fi, d, cc)
                except Exception:
                    continue
                if np.isfinite(q['cliff']) and q['cliff_err'] > 0:
                    z[j] = (100 * q['cliff'] - _R['mid'][g, j]) / np.hypot(100 * q['cliff_err'], _R['inner'][g, j])
            best = -np.inf
            for j in J[1:-1]:
                t = z[j - 1:j + 2]
                if np.isfinite(t).all():
                    best = max(best, float(np.median(t)))
            out[it, idp] = best >= bar
    return s_, out


def main():
    from multiprocessing import Pool
    name = sys.argv[1]
    out = P.out_dir(name)
    ref = np.load(os.path.join(out, 'search3_groups.npz'))
    rows = np.load(os.path.join(out, 'rows.npy'), mmap_mode='r')
    rng = np.random.default_rng(7)
    pick = rng.choice(len(ref['judged_star']), min(3000, len(ref['judged_star'])), replace=False)
    jobs = [(int(ref['judged_star'][o]), int(np.searchsorted(rows['star'], int(ref['judged_star'][o]))), int(np.searchsorted(rows['star'], int(ref['judged_star'][o]), side='right')),
             int(ref['judged_group'][o])) for o in pick]
    with Pool(6, initializer=init, initargs=(name,)) as pool:
        res = list(pool.imap_unordered(star, jobs, chunksize=50))
    found = np.array([r[1] for r in res])
    print('%d real stars; bar of the zone 0.92 to 1.04 um: %.1f' % (len(res), float(ref['zone_bar'][1])))
    print('share of stars in which a fake edge with the shape of a silicon sheet is found, by the share of light hidden where the sheet is fully opaque')
    print('   sheet        ' + '  '.join('%4.0f%%' % (100 * dp) for dp in DEPTHS))
    for it, th in enumerate(THICK):
        print('   %.2f mm     ' % (th / 1000.0) + '  '.join('%4.0f%%' % (100 * found[:, it, idp].mean()) for idp in range(len(DEPTHS))))


if __name__ == '__main__':
    main()
