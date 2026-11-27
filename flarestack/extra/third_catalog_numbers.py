#!/usr/bin/env python3
"""Numbers before a run on the third TESS flare catalogue (Lin and others 2024, VizieR J/AJ/168/234, sectors 1 to 72).

    python -I extra/third_catalog_numbers.py <flarestack folder> <folder for the catalogue copy> [--sectors]

Counts its stars that we have not run, estimates how many would be testable from how comparable stars fared
in our runs, and with --sectors asks the archive's catalogue for their 2-minute sectors (no light curves).
"""
import csv, os, re, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
root, cat = sys.argv[1], sys.argv[2]
sys.path.insert(0, root)
import flarestack as fs

path = os.path.join(cat, 'table10.tsv')
if not os.path.exists(path):
    os.makedirs(cat, exist_ok=True)
    txt = fs.http_get(fs.VIZIER + '?-source=J/AJ/168/234/table10&-out=TIC&-out=Teff&-out=Rad&-out=Nf&-out=Prot&-out=Tmag&-out.max=unlimited', timeout=900).decode()
    rows = [l for l in txt.splitlines() if l and l.lstrip()[:1].isdigit() and '\t' in l]
    open(path, 'w').write('\n'.join(rows) + '\n')
num = lambda v: float(v) if v.strip() not in ('',) else np.nan
stars = []
for l in open(path):
    p = l.rstrip('\n').split('\t')
    stars.append(dict(id=p[0].strip(), teff=num(p[1]), rad=num(p[2]), nf=num(p[3]), prot=num(p[4]), tmag=num(p[5])))
summ = {r['id']: r for r in csv.DictReader(open(os.path.join(root, 'out_v2', 'summary.csv')))}
yang = {l.split()[0] for l in open(os.path.join(root, 'targets_all.txt')) if l.strip() and not l.startswith('#')}
seli_all = {r['TIC'] for r in csv.DictReader(open(os.path.join(os.path.dirname(cat), 'seli_2025', 'Table2_flaring_star_catalog.csv'), newline=''))}
bad = {l.split()[0] for l in open(os.path.join(root, 'out_v2', 'left_out.txt')) if l.strip() and not l.startswith('#')}
have = set(summ) | yang | seli_all                      # run already, or left out on purpose (hot stars of the second catalogue)
nf = np.array([s['nf'] for s in stars]); teff = np.array([s['teff'] for s in stars])
known = np.array([s['id'] in have for s in stars]); hot = teff >= 6500
print('stars in the third list: %d; already run or left out: %d; new: %d, of them hotter than 6,500 K: %d' % (len(stars), known.sum(), (~known).sum(), (~known & hot).sum()))
new = ~known & ~hot
print('new stars kept: %d; cooler than 4,000 K: %d; 4,000 to 5,000 K: %d; 5,000 to 6,500 K: %d; unknown temperature: %d' % (new.sum(), (new & (teff < 4000)).sum(), (new & (teff >= 4000) & (teff < 5000)).sum(), (new & (teff >= 5000) & (teff < 6500)).sum(), (new & ~np.isfinite(teff)).sum()))
def testable(i):
    r = summ.get(i)
    return bool(r) and bool(r['n_short']) and float(r['n_short']) >= 12 and i not in bad
tst = np.array([testable(s['id']) for s in stars])
only2 = np.array([s['id'] in summ and s['id'] not in yang for s in stars])        # run by us, but only the second catalogue listed it: the fair comparison
print('\nhow comparable stars fared, by their flare count in the third list (testable = 12 usable big flares and real flares):')
print('   flares | all stars run before: n, testable | stars only the second list had: n, testable | new stars | expected testable')
total = 0.0
bins = [(1, 2), (3, 4), (5, 9), (10, 19), (20, 49), (50, 10**6)]
for a, b in bins:
    m = (nf >= a) & (nf <= b)
    c1, c2, n = m & known & np.array([s['id'] in summ for s in stars]), m & only2, m & new
    f1 = tst[c1].mean() if c1.sum() else 0.0; f2 = tst[c2].mean() if c2.sum() else 0.0
    total += f2 * n.sum()
    print('   %3s to %-5s | %5d, %4d (%2.0f%%) | %5d, %4d (%2.0f%%) | %5d | %5.0f' % (a, b if b < 10**6 else 'more', c1.sum(), tst[c1].sum(), 100 * f1, c2.sum(), tst[c2].sum(), 100 * f2, n.sum(), f2 * n.sum()))
print('   expected testable among the %d new stars: about %.0f' % (new.sum(), total))
order = sorted((s for s, k in zip(stars, new) if k), key=lambda s: -s['nf'])
lists = {'targets_lin_5plus.txt': [s for s in order if s['nf'] >= 5], 'targets_lin_1to4.txt': [s for s in order if s['nf'] < 5]}
cnt = {}
if '--sectors' in sys.argv:
    ids = [s['id'] for s in order]
    blocks = [ids[i:i + 40] for i in range(0, len(ids), 40)]
    def ask(block):
        return {k: len({m.group(1) for u in v for m in [re.search(r'-s(\d{4})-', str(u))] if m}) for k, v in fs.tess_urls_many(block).items()}
    with ThreadPoolExecutor(4) as ex:
        for part in ex.map(ask, blocks):
            cnt.update(part)
frac = {}
for a, b in bins:
    c2 = (nf >= a) & (nf <= b) & only2
    frac[(a, b)] = tst[c2].mean() if c2.sum() else 0.0
p = lambda n: next(v for (a, b), v in frac.items() if a <= n <= b)
for name, lst in lists.items():
    with open(os.path.join(root, name), 'w') as fh:
        fh.write('# TESS flare stars of Lin and others 2024 (VizieR J/AJ/168/234) that are in neither of the two lists run before, none hotter than 6,500 K; most flares first\n' + '\n'.join(s['id'] for s in lst) + '\n')
    ns = sum(cnt.get(s['id'], 0) for s in lst)
    print('%-22s %5d stars%s, expected testable about %3.0f' % (name, len(lst), (', %6d sectors, about %4.1f GB' % (ns, ns * 1.9e-3)) if cnt else '', sum(p(s['nf']) for s in lst)))
if cnt:
    c = np.array([cnt.get(s['id'], 0) for s in order])
    print('2-minute sectors of the new stars: median %d per star; stars with none %d; with 1: %d; 2 to 5: %d; 6 or more: %d' % (np.median(c), (c == 0).sum(), (c == 1).sum(), ((c >= 2) & (c <= 5)).sum(), (c >= 6).sum()))
