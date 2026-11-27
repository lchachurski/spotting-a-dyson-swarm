#!/usr/bin/env python3
"""Catalogue temperatures for the TESS stars, and the list of hot ones to leave out of the search.

    python -I extra/tess_temperatures.py <flarestack folder> <folder for the catalogue copies>

Temperatures come from the two flare catalogues (Yang and others 2023, table 1; Seli and others 2025, table 2).
Writes out_v2/hot_stars.txt: every catalogue star hotter than 6,500 K.
"""
import csv, os, sys
import numpy as np
root, cat = sys.argv[1], sys.argv[2]
sys.path.insert(0, root)
import flarestack as fs
HOT = 6500.0
path = os.path.join(cat, 'yang_2023', 'stars.tsv')
if not os.path.exists(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    txt = fs.http_get(fs.VIZIER + '?-source=J/A%2BA/669/A15/table1&-out=TIC&-out=Teff&-out=Rad&-out.max=unlimited', timeout=900).decode()
    seen, rows = set(), []
    for l in txt.splitlines():
        p = l.split('\t')
        if len(p) >= 3 and p[0].strip().isdigit() and p[0].strip() not in seen:
            seen.add(p[0].strip()); rows.append('%s\t%s\t%s' % (p[0].strip(), p[1].strip(), p[2].strip()))
    open(path, 'w').write('\n'.join(rows) + '\n')
num = lambda v: float(v) if v not in ('', None) else np.nan
teff, rad = {}, {}
for l in open(path):
    k, t, r = l.rstrip('\n').split('\t')
    teff[k], rad[k] = num(t), num(r)
seli = os.path.join(cat, 'seli_2025', 'Table2_flaring_star_catalog.csv')
n_seli = 0
if os.path.exists(seli):
    for r in csv.DictReader(open(seli, newline='')):
        if not np.isfinite(teff.get(r['TIC'], np.nan)) and r['Teff']:
            teff[r['TIC']] = num(r['Teff']); n_seli += 1
print('temperatures known for %d catalogue stars (%d of them only from the second catalogue)' % (sum(np.isfinite(v) for v in teff.values()), n_seli))
hot = sorted((k for k, v in teff.items() if v >= HOT), key=int)
out = os.path.join(root, 'out_v2')
with open(os.path.join(out, 'hot_stars.txt'), 'w') as fh:
    fh.write('# TESS catalogue stars hotter than %d K (Yang and others 2023, Seli and others 2025)\n' % HOT + '\n'.join(hot) + '\n')
print('hotter than %d K: %d stars, written to out_v2/hot_stars.txt' % (HOT, len(hot)))
t = list(csv.DictReader(open(os.path.join(out, 'stage2.csv'))))
f = lambda r, k: float(r[k]) if r.get(k) else -9.0
T = np.array([teff.get(r['id'], np.nan) for r in t]); R = np.array([rad.get(r['id'], np.nan) for r in t])
print('stars in the search table: %d; cooler than 4,000 K: %d; 4,000 to 5,000 K: %d; 5,000 to 6,500 K: %d; hotter: %d; unknown: %d; radius above 2 Suns: %d' % (
    len(t), (T < 4000).sum(), ((T >= 4000) & (T < 5000)).sum(), ((T >= 5000) & (T < HOT)).sum(), (T >= HOT).sum(), (~np.isfinite(T)).sum(), (R > 2).sum()))
zc = [(f(r, k), r['id']) for r in t for k in ('zc_short', 'zc_long') if r.get(k)]
thr = max(5.0, max(zc)[0] + 0.5)
top = sorted(zc, reverse=True)[:4]
print('threshold %.2f; the highest chance scores: %s' % (thr, ', '.join('%.2f (TIC %s, %s K)' % (z, i, ('%.0f' % teff[i]) if np.isfinite(teff.get(i, np.nan)) else '?') for z, i in top)))
print('stars above the threshold:')
for r in sorted(t, key=lambda r: -max(f(r, 'z_short'), f(r, 'z_long'))):
    z = max(f(r, 'z_short'), f(r, 'z_long'))
    if z >= thr:
        w = 'short' if f(r, 'z_short') >= f(r, 'z_long') else 'long'
        k = r['id']
        print('   TIC %-10s score %5.2f  %-24s %6s K  %5s Rsun%s' % (k, z, r['verdict_' + w], ('%.0f' % teff[k]) if np.isfinite(teff.get(k, np.nan)) else '?', ('%.2f' % rad[k]) if np.isfinite(rad.get(k, np.nan)) else '?', '   HOT' if teff.get(k, 0) >= HOT else ''))
