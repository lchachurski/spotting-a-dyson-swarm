#!/usr/bin/env python3
"""look.py: the spectrum of single stars of a patch, as numbers and as a picture.

    python extra/look.py kepler_interim 2073883718340256000 [more Gaia DR3 ids ...]

Prints the star's brightness in steps of 0.05 micrometres, each relative to the star's own median (so a cliff shows
as a jump in the row), with the number of images in each step, and writes out_patch_<name>/look/<id>.png.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import patch as P, step


def main():
    name, ids = sys.argv[1], [int(v) for v in sys.argv[2:]]
    out = P.out_dir(name)
    cat = P.load_catalogue(name)
    rows = np.load(os.path.join(out, 'rows.npy'), mmap_mode='r'); img = np.load(os.path.join(out, 'images.npy'))
    edges = np.arange(0.75, 1.651, 0.05)
    print('%-20s %s' % ('micrometres from', ' '.join('%5.2f' % e for e in edges[:-1])))
    for sid in ids:
        i = np.where(cat['source_id'] == sid)[0]
        if not len(i):
            print(sid, 'not in the list'); continue
        a, b = np.searchsorted(rows['star'], i[0]), np.searchsorted(rows['star'], i[0], side='right')
        r = rows[a:b]
        det, mjd = img['det'][r['img']], img['mjd'][r['img']]
        w, f = r['wave'].astype(float), r['f5'].astype(float)
        k = np.isfinite(f) & (f > 0) & (r['bad_core'] == 0) & (w >= step.RANGE[0]) & (w <= step.RANGE[1])
        w, f, d, t = w[k], f[k], det[k].astype(float), mjd[k]
        med = np.median(f)
        line, cnt = [], []
        for lo, hi in zip(edges[:-1], edges[1:]):
            m = (w >= lo) & (w < hi)
            line.append('%5.2f' % (np.median(f[m]) / med) if m.sum() >= 3 else '    .'); cnt.append('%5d' % m.sum())
        print('%-20d %s   (%.1f mJy, %d images)' % (sid, ' '.join(line), med / 1e3, len(w)))
        print('%-20s %s' % ('   images', ' '.join(cnt)))
        lab = np.zeros(len(t), int); o = np.argsort(t)
        for x, y in zip(o[:-1], o[1:]):
            lab[y] = lab[x] + (t[y] - t[x] > 60)
        for v in np.unique(lab):
            m1, m2 = (lab == v) & (d == 1), (lab == v) & (d == 2)
            print('   visit around MJD %.0f: %3d images; detector 1 at %.3f of the median, detector 2 at %.3f' % (np.mean(t[lab == v]), (lab == v).sum(), np.median(f[m1]) / med if m1.sum() > 2 else np.nan,
                                                                                                                  np.median(f[m2]) / med if m2.sum() > 2 else np.nan))
        o_ = step.fit(w, f, d); s = step.scan(w, f, d)
        free = (s[:, 0] < step.JOIN_ZONE[0]) | (s[:, 0] > step.JOIN_ZONE[1]); z = np.where(free, s[:, 1] / s[:, 2], -np.inf); j = int(np.argmax(z))
        rr = {'name': str(sid), 'images': len(w), 'scatter_pct': round(100 * o_['rms'], 2), 'join_pct': round(100 * o_['join'], 2), '_data': (w, f, d, t), '_fit': o_, '_scan': s}
        step.picture(rr, os.path.join(out, 'look_tmp'))
        os.makedirs(os.path.join(out, 'look'), exist_ok=True)
        os.replace(os.path.join(out, 'look_tmp', 'pictures', '%d.png' % sid), os.path.join(out, 'look', '%d.png' % sid))


if __name__ == '__main__':
    main()
