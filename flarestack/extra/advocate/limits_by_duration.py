"""Round 3, point 4: the upper limits for every step length the search covers (final search, 95%: 3 / number of stars
in which a fake step of that height and length passes all five checks)."""
import csv, numpy as np
f = lambda x: float(x) if x not in ('', 'None', 'nan') else np.inf
print('== limits by step length')
for mission, d, ppm in (('TESS', 'out_v3', 2000), ('TESS', 'out_v3', 5000), ('Kepler', 'out_kepler', 500), ('Kepler', 'out_kepler', 1000), ('Kepler', 'out_kepler', 2000)):
    rows = list(csv.DictReader(open(d + '/stage2_repaired.csv')))
    out = []
    for hold, w in (('1.5', 'short'), ('2', 'short'), ('2.5', 'short'), ('3', 'short'), ('4', 'long'), ('6', 'long'), ('8', 'long'), ('10', 'long')):
        ok = [x for x in rows if float(x['n_' + w] or 0) >= 12]
        n = sum(f(x['found_%sh_ppm' % hold]) <= ppm for x in ok)
        out.append('%s h: %d of %d (%s)' % (hold, n, len(ok), ('<%.2f%%' % (300.0 / n)) if n else 'none'))
    print('   %s, step of %.2f%%: ' % (mission, ppm / 1e4) + '; '.join(out))
