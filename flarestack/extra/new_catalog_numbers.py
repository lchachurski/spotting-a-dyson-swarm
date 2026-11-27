#!/usr/bin/env python3
"""Numbers before a run on a newer flare catalogue (Seli and others 2025, TESS sectors 1 to 69).

    python -I extra/new_catalog_numbers.py <flarestack folder> <folder with Table2_flaring_star_catalog.csv> [--sectors]

Counts the stars that are not in our list (Yang and others 2023), estimates how many of them would be
testable from how the stars common to both lists fared in our run, and with --sectors asks the archive's
catalogue how many 2-minute sectors the new stars have (no light curve is downloaded).
"""
import csv, os, re, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
root, cat = sys.argv[1], sys.argv[2]
sys.path.insert(0, root)
import flarestack as fs

stars = list(csv.DictReader(open(os.path.join(cat, 'Table2_flaring_star_catalog.csv'), newline='')))
ours = {l.split()[0] for l in open(os.path.join(root, 'targets_all.txt')) if l.strip() and not l.startswith('#')}
summ = {r['id']: r for r in csv.DictReader(open(os.path.join(root, 'out_v2', 'summary.csv')))}
num = lambda v: float(v) if v not in ('', None) else np.nan
nfl = np.array([num(s['num_flares']) for s in stars]); teff = np.array([num(s['Teff']) for s in stars]); nsec = np.array([num(s['num_sectors']) for s in stars])
known = np.array([s['TIC'] in ours for s in stars])
print('stars in the new list: %d; already in ours: %d; new: %d' % (len(stars), known.sum(), (~known).sum()))
print('new stars by temperature: cooler than 4,000 K: %d; 4,000 to 5,000 K: %d; 5,000 to 6,500 K: %d; hotter: %d; unknown: %d' % (
    (~known & (teff < 4000)).sum(), (~known & (teff >= 4000) & (teff < 5000)).sum(), (~known & (teff >= 5000) & (teff < 6500)).sum(), (~known & (teff >= 6500)).sum(), (~known & ~np.isfinite(teff)).sum()))
testable = np.array([bool(summ.get(s['TIC'], {}).get('n_short')) and float(summ[s['TIC']]['n_short']) >= 12 for s in stars])
curves = np.array([bool(summ.get(s['TIC'], {}).get('n_short') or summ.get(s['TIC'], {}).get('n_long')) for s in stars])
print('\nhow the stars common to both lists fared in our run, by their flare count in the new list:')
print('   flares in new list | common stars | with curves | testable | new stars | expected testable among the new')
total = 0.0
bins = [(1, 2), (3, 4), (5, 9), (10, 19), (20, 49), (50, 10**6)]
for a, b in bins:
    m = (nfl >= a) & (nfl <= b)
    c, n = m & known, m & ~known
    frac = testable[c].mean() if c.sum() else 0.0
    total += frac * n.sum()
    print('   %5s to %-7s      | %6d       | %6d      | %5d (%2.0f%%) | %6d   | %6.0f' % (a, b if b < 10**6 else 'more', c.sum(), curves[c].sum(), testable[c].sum(), 100 * frac, n.sum(), frac * n.sum()))
print('   expected testable among the %d new stars: about %.0f' % ((~known).sum(), total))
cool = ~known & (teff < 4000)
tc = sum((testable[(nfl >= a) & (nfl <= b) & known].mean() if ((nfl >= a) & (nfl <= b) & known).sum() else 0) * ((nfl >= a) & (nfl <= b) & cool).sum() for a, b in bins)
print('   of which cooler than 4,000 K: about %.0f of %d' % (tc, cool.sum()))
new_ids = [s['TIC'] for s, k in zip(stars, known) if not k]
with open(os.path.join(root, 'targets_seli_new.txt'), 'w') as fh:
    fh.write('# TESS flare stars of Seli and others 2025 (sectors 1 to 69) that are not in the Yang and others 2023 list\n' + '\n'.join(new_ids) + '\n')
print('\nwritten targets_seli_new.txt (%d stars)' % len(new_ids))
if '--sectors' in sys.argv:
    blocks = [new_ids[i:i + 40] for i in range(0, len(new_ids), 40)]
    def ask(block):
        return {k: len({m.group(1) for u in v for m in [re.search(r'-s(\d{4})-', str(u))] if m}) for k, v in fs.tess_urls_many(block).items()}
    cnt = {}
    with ThreadPoolExecutor(4) as ex:
        for part in ex.map(ask, blocks):
            cnt.update(part)
    c = np.array([cnt.get(k, 0) for k in new_ids])
    print('2-minute sectors of the new stars: %d in all; median %d per star; stars with none: %d; with 1: %d; 2 to 5: %d; 6 to 12: %d; 13 or more: %d' % (
        c.sum(), np.median(c), (c == 0).sum(), (c == 1).sum(), ((c >= 2) & (c <= 5)).sum(), ((c >= 6) & (c <= 12)).sum(), (c >= 13).sum()))
    print('download at 1.9 MB per sector: about %.0f GB' % (c.sum() * 1.9e-3))
    with open(os.path.join(root, 'extra', 'seli_new_sector_counts.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['id', 'sectors_2min']); w.writerows([k, cnt.get(k, 0)] for k in new_ids)
