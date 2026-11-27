#!/usr/bin/env python3
"""fake_cliffs.py: hide a known share of the light bluer than a cutoff in real spectra, and see whether the search finds it.

    python extra/fake_cliffs.py out_pilot

The bar a cliff has to clear is set by the ordinary stars themselves: the highest score any of them reaches without a
fake cliff, plus half a point (the rule used for ideas 1 and 2). A fake cliff counts as found if the score at its own
cutoff clears that bar.
"""
import glob, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import step

CUTS = (0.87, 0.95, 1.00, 1.05, 1.20, 1.30, 1.40)
DEPTHS = (0.03, 0.05, 0.08, 0.10, 0.15, 0.20)


def main():
    out = sys.argv[1]
    stars = {}
    for p in sorted(glob.glob(os.path.join(out, '*.csv'))):
        if os.path.basename(p).startswith('step'):
            continue
        w, f, det, mjd = step.load(p)
        if len(w) >= 40 and (det == 1).sum() >= 15 and (det == 2).sum() >= 15:
            stars[os.path.basename(p)[:-4]] = (w, f, det)
    free = (step.GRID < step.JOIN_ZONE[0]) | (step.GRID > step.JOIN_ZONE[1])
    base = {}
    for n, (w, f, det) in stars.items():
        s = step.scan(w, f, det)
        base[n] = s
    top = max(float(np.max((s[:, 1] / s[:, 2])[free])) for s in base.values())
    thr = max(5.0, top + 0.5)
    bright = [n for n, (w, f, det) in stars.items() if np.median(f) > 15e3]
    print('%d stars, %d of them brighter than 15 mJy. Highest score without a fake cliff: %.1f. Bar to clear: %.1f' % (len(stars), len(bright), top, thr))
    print('\nshare of the stars brighter than 15 mJy in which a sharp fake cliff is found, by cutoff (columns) and depth (rows)')
    print('   depth    ' + '  '.join('%.2f um' % c for c in CUTS))
    rec = {}
    for d in DEPTHS:
        line = []
        for c in CUTS:
            found, got = 0, []
            for n in bright:
                w, f, det = stars[n]
                o = step.fit(w, step.inject(w, f, d, c), det, c)
                j = int(np.argmin(abs(step.GRID - c)))
                got.append(o['cliff'] - base[n][j, 1])
                found += o['cliff'] / o['cliff_err'] >= thr
            line.append('%5.0f%% ' % (100.0 * found / len(bright)))
            rec[(d, c)] = np.median(got)
        print('   %3.0f%%    ' % (100 * d) + '  '.join(line))
    print('\nmedian depth given back, as a share of the depth put in: ' + ', '.join('%.2f um: %.2f' % (c, rec[(0.10, c)] / 0.10) for c in CUTS))
    print('\nthe same for an edge shaped like a silicon sheet 200 micrometres thick (found: the fitted depth of that shape is %.1f times its uncertainty or more,' % thr)
    print('and above the largest depth any star shows without a fake edge)')
    b = {n: step.silicon_fit(*stars[n], 200) for n in bright}
    top_si = max(o['cliff'] for o in b.values())
    for d in (0.05, 0.10, 0.15, 0.20, 0.30):
        found = 0
        for n in bright:
            w, f, det = stars[n]
            o = step.silicon_fit(w, f * (1 - d * step.silicon(w, 200) / step.silicon(0.76, 200)), det, 200)
            found += (o['cliff'] / o['cliff_err'] >= thr) and (o['cliff'] > top_si)
        print('   %3.0f%% of the light hidden: found in %3.0f%% of the stars' % (100 * d, 100.0 * found / len(bright)))
    print('   (largest depth of that shape without a fake edge: %.1f%%; typical uncertainty %.1f%%)' % (100 * top_si, 100 * np.median([o['cliff_err'] for o in b.values()])))


if __name__ == '__main__':
    main()
