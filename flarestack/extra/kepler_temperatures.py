#!/usr/bin/env python3
"""Kepler: add the catalogue temperature to the stars that scored above the threshold, and count the hot ones.

    python extra/kepler_temperatures.py out_kepler

The flare reflex is an idea about small cool stars. The Kepler flare list also holds hot stars, where the
listed "flares" are often crests of a pulsation. This marks stars hotter than 6,500 K and writes their ids to
<out>/hot_stars.txt, which the search can leave out:  python afterglow.py out_kepler --skip out_kepler/hot_stars.txt
"""
import csv, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import flarestack as fs

HOT = 6500

if __name__ == '__main__':
    out = sys.argv[1]
    txt = fs.http_get(fs.VIZIER + '?-source=J/ApJS/241/29/table1&-out=KIC,Nf,Teff,logg&-out.max=unlimited', timeout=300).decode('utf-8', 'replace')
    cat = {}
    for l in txt.splitlines():
        p = [x.strip() for x in l.split('\t')]
        if len(p) >= 4 and p[0].isdigit():
            cat[p[0]] = (float(p[2]) if p[2] else np.nan, float(p[3]) if p[3] else np.nan)
    rows = list(csv.DictReader(open(os.path.join(out, 'stage2.csv'))))
    num = lambda v: float(v) if v not in ('', None) else -9.0
    zc = max(num(r[k]) for r in rows for k in ('zc_short', 'zc_long'))
    thr = max(5.0, zc + 0.5)
    T = np.array([cat.get(r['id'], (np.nan, np.nan))[0] for r in rows])
    print('%d stars searched; catalogue temperature known for %d; hotter than %d K: %d (%.0f%%); cooler than 4,000 K: %d' % (
        len(rows), int(np.isfinite(T).sum()), HOT, int((T > HOT).sum()), 100 * np.mean(T > HOT), int((T < 4000).sum())))
    with open(os.path.join(out, 'hot_stars.txt'), 'w') as fh:
        fh.write('# Kepler stars hotter than %d K in the Yang and Liu 2019 catalogue (all %d of the catalogue, not only those searched)\n' % (HOT, sum(1 for v in cat.values() if v[0] > HOT)))
        fh.writelines('%s\n' % k for k, v in sorted(cat.items(), key=lambda kv: int(kv[0])) if v[0] > HOT)
    hi = [r for r in rows if max(num(r['z_short']), num(r['z_long'])) >= thr]
    print('threshold %.2f; %d stars above it, of which hot: %d' % (thr, len(hi), sum(1 for r in hi if cat.get(r['id'], (0, 0))[0] > HOT)))
    for r in sorted(hi, key=lambda r: -max(num(r['z_short']), num(r['z_long']))):
        w = 'short' if num(r['z_short']) >= num(r['z_long']) else 'long'
        t, g = cat.get(r['id'], (np.nan, np.nan))
        print('   KIC %-9s score %5.2f  %-24s %5.0f K, log g %.2f%s' % (r['id'], num(r['z_' + w]), r['verdict_' + w], t, g, '   <- hot star, set aside' if t > HOT else ''))
