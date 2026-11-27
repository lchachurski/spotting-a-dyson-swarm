#!/usr/bin/env python3
"""interim.py: search what a running patch has read so far, without touching the run.

    python extra/interim.py kepler

Copies nothing but small things: the pieces written so far are read, joined and sorted into out_patch_<name>_interim/,
and the first search is run on that. The star and image lists are shared with the run through links.
Says which declinations are complete: the run sweeps the patch in strips, and only stars whose every image has
been read give a full spectrum.
"""
import glob, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import patch as P


def main():
    name = sys.argv[1]
    iname = name + '_interim'
    src, dst = P.out_dir(name), P.out_dir(iname)
    for f in ('stars_%s.csv', 'images_%s_spherex_dr1.csv', 'images_%s_spherex_qr3.csv'):
        a, b = os.path.join(P.CAT, f % name), os.path.join(P.CAT, f % iname)
        if not os.path.exists(b):
            os.symlink(a, b)
    imgs = P.load_images(name)
    mjd = np.full(len(imgs), np.nan)
    for l in open(os.path.join(src, 'done.txt')):
        v = l.split(); mjd[int(v[1])] = float(v[2])
    parts = []
    for p in sorted(glob.glob(os.path.join(src, 'chunks', '*.npy'))):
        try:
            parts.append(np.load(p))
        except Exception:
            pass                                    # the piece being written at this moment
    rows = np.concatenate(parts); del parts
    rows = rows[np.isfinite(mjd[rows['img']])]
    rows = rows[np.argsort(rows['star'], kind='stable')]
    np.save(os.path.join(dst, 'rows.npy'), rows)
    np.save(os.path.join(dst, 'images.npy'), np.array([(r['det'], mjd[r['i']]) for r in imgs], dtype=[('det', 'i1'), ('mjd', 'f8')]))
    done = np.isfinite(mjd)
    strip = np.array([round(r['dec'] / 3.0) for r in imgs])
    full = [s for s in np.unique(strip) if done[strip == s].all()]
    top = max([s for s in full if all(t in full for t in np.unique(strip) if t <= s)], default=None)
    limit = None if top is None else 3.0 * top - 1.0
    open(os.path.join(dst, 'complete_below_dec.txt'), 'w').write('%s\n' % limit)
    P.log(iname, 'interim: %d images of %d read, %d measurements; strips complete up to %s, so stars south of declination %s have every image' % (
        int(done.sum()), len(imgs), len(rows), top, limit))
    P.search(iname)


if __name__ == '__main__':      # without this guard every helper process would run the whole script again
    main()
