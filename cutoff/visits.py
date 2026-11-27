#!/usr/bin/env python3
"""visits.py: did a star change between SPHEREx visits, and if so, did the change have a cliff?

SPHEREx comes back to every star about every six months. Reads the tables written by spectra.py, divides each star
by its own smooth curve (step.py), and compares the visits with each other, detector by detector.

    python visits.py out_pilot

- change: how much brighter or dimmer the star was in one visit than in the other, in each detector (0.75 to 1.11 and
  1.10 to 1.65 micrometres);
- colour of the change: the change in detector 1 minus the change in detector 2. A swarm of panels that are see-through
  beyond a cutoff near 1.1 micrometres would dim detector 1 and leave detector 2 alone. Spots on the star and dust dim both.

For ordinary stars both numbers should be zero; their scatter says how small a change could be seen.
"""
import glob, os, sys
import numpy as np
import step

GAP = 60.0      # days without images that separate two visits
MIN = 8         # images a visit needs in a detector


def visits(mjd):
    order = np.argsort(mjd); lab = np.zeros(len(mjd), int); v = 0
    for a, b in zip(order[:-1], order[1:]):
        if mjd[b] - mjd[a] > GAP:
            v += 1
        lab[b] = v
    return lab


def main():
    out = sys.argv[1]
    rows = []
    for p in sorted(glob.glob(os.path.join(out, '*.csv'))):
        if os.path.basename(p).startswith('step'):
            continue
        w, f, det, mjd = step.load(p)
        if len(w) < 40 or (det == 1).sum() < 15 or (det == 2).sum() < 15:
            continue
        o = step.fit(w, f, det)
        r = f / o['base'] / (1 + o['join'] * (det == 2)) - 1
        lab = visits(mjd)
        lev = {}
        for v in np.unique(lab):
            for d in (1, 2):
                k = (lab == v) & (det == d) & o['keep']
                if k.sum() >= MIN:
                    lev[(v, d)] = (np.median(r[k]), 1.2533 * np.std(r[k]) / np.sqrt(k.sum()), np.mean(mjd[k]))
        vs = sorted(set(v for v, d in lev if (v, 1) in lev and (v, 2) in lev))
        for a, b in zip(vs[:-1], vs[1:]):
            c1 = lev[(b, 1)][0] - lev[(a, 1)][0]; c2 = lev[(b, 2)][0] - lev[(a, 2)][0]
            e1 = np.hypot(lev[(b, 1)][1], lev[(a, 1)][1]); e2 = np.hypot(lev[(b, 2)][1], lev[(a, 2)][1])
            rows.append((os.path.basename(p)[:-4], np.median(f) / 1e3, lev[(a, 1)][2], lev[(b, 1)][2], 100 * c1, 100 * e1, 100 * c2, 100 * e2))
    print('%-20s %8s  %-12s %-12s %22s %22s %18s' % ('star', 'mJy', 'visit', 'next visit', 'change det 1 (%)', 'change det 2 (%)', 'colour of change'))
    for n, m, ta, tb, c1, e1, c2, e2 in rows:
        print('%-20s %8.2f  MJD %-8.0f MJD %-8.0f %12.2f +- %4.2f %15.2f +- %4.2f %12.2f +- %4.2f' % (n, m, ta, tb, c1, e1, c2, e2, c1 - c2, np.hypot(e1, e2)))
    a = np.array([r[1:] for r in rows], float)
    rob = lambda v: 1.4826 * np.median(abs(v - np.median(v)))
    for label, k in (('all stars', a[:, 0] > 0), ('stars brighter than 10 mJy', a[:, 0] > 10)):
        print('%s, %d pairs of visits: change in detector 1: scatter %.2f%%; detector 2: %.2f%%; colour of the change: %.2f%% (listed uncertainty %.2f%%)' % (
            label, k.sum(), rob(a[k, 3]), rob(a[k, 5]), rob(a[k, 3] - a[k, 5]), np.median(np.hypot(a[k, 4], a[k, 6]))))


if __name__ == '__main__':
    main()
