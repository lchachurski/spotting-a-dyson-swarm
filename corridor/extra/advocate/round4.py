#!/usr/bin/env python3
"""Checks for round 4 of the debate on the corridor paper (1 December 2026). Saved tables and one saved picture only.

Part 1  The advocate: "you conceded too much on point 2.1". How the counts of the temperate planets change with the
        number of usable transits that is asked for (the search's own rule asks for four).
Part 2  Point 4.1: the temperate planets by radius.
Part 3  Point 4.2: K01192.01, one of the two objects above the threshold. Its saved numbers in both kinds of data, and
        where its record has gaps, read from the saved picture out_look/K01192.01.png (made on 14 November 2026).

    ../flarestack/.venv/bin/python -B extra/advocate/round4.py        # about half a minute on 8 cores
"""
import csv, json, os, sys
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import response as R

X = (0.1, 0.2, 0.3, 0.5)
FR = (1e-3, 1e-2)
NEEDS = (4, 3, 2, 0)


def one(pl):
    out = dict(koi=pl['koi'])
    seed = int(pl['koi'][1:6]) + 7                                   # the draws that response.py uses for its smallest lane
    for x in X:
        r0, c = R.response(pl['period'], pl['T'], pl['hw'], x, pl['b'], exact=True, Tc=pl['Tc'])
        for fr in FR:
            for need in NEEDS:
                z = R.found(pl, r0, c, 1e6 * fr * (1 - x) ** 2, seed, need)
                out['x%g_f%g_n%d' % (x, fr, need)] = int(z >= R.MARGIN * pl['thr'])
    out['epochs'] = {float(f): (p.get('epochs') or 0) for f, p in pl['per_f'].items()}
    return out


def runs(mask):
    idx = np.flatnonzero(mask)
    if not len(idx):
        return []
    return [(int(g[0]), int(g[-1])) for g in np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)]


def picture_gaps(path):
    """Where the left panel of the saved picture has points: the binned averages (blue), on the picture's own axis."""
    import matplotlib.image as mi
    a = mi.imread(path)[..., :3] * 255
    dark = (a < 90).all(axis=2)
    rows = [0.5 * (p + q) for p, q in runs(dark.sum(axis=1) > 0.6 * a.shape[1])]
    cols = [0.5 * (p + q) for p, q in runs(dark.sum(axis=0) > 0.45 * a.shape[0])]
    assert len(rows) == 2 and len(cols) == 4, (rows, cols)
    top, bot, left, right = int(round(rows[0])), int(round(rows[1])), int(round(cols[0])), int(round(cols[1]))
    ink = (a < 140).all(axis=2)
    xt = [0.5 * (p + q) + left - 2 for p, q in runs(ink[bot + 1, left - 2:right + 3])]
    yt = [0.5 * (p + q) + top - 2 for p, q in runs(ink[top - 2:bot + 3, left - 1])]
    assert len(xt) == 7 and len(yt) == 7, (xt, yt)
    px = np.polyfit(xt, [-15, -10, -5, 0, 5, 10, 15], 1)             # the labels under the left panel
    py = np.polyfit(yt, [30000, 20000, 10000, 0, -10000, -20000, -30000], 1)
    blue = (a[..., 2] > 140) & (a[..., 0] < 110)
    blue[:top + 1] = False; blue[bot:] = False; blue[:, :left + 1] = False; blue[:, right:] = False
    blue[:int(np.polyval(np.polyfit([30000, -30000], [yt[0], yt[-1]], 1), 18000))] = False     # the legend's own marker, above +18,000 ppm
    groups = []
    for p, q in runs(blue.any(axis=0)):
        ys = [np.flatnonzero(blue[:, c]).mean() for c in (p, q)]
        groups.append((np.polyval(px, p), np.polyval(px, q), np.polyval(py, ys[0]), np.polyval(py, ys[1])))
    return groups, abs(px[0])


if __name__ == '__main__':
    cat = {r['kepoi_name']: r for r in csv.DictReader(open(os.path.join(HERE, 'data_catalogs', 'koi_cumulative.csv')))}
    num = R.num
    pls = [p for p in R.planets() if 0.2 <= num(cat[p['koi']]['koi_insol']) <= 5]
    with Pool(8) as pool:
        rows = pool.map(one, pls, chunksize=8)

    print('PART 1. Usable transits. %d planets that receive 0.2 to 5 times the Earth\'s light; margin of 30%%' % len(rows))
    mx = np.array([max(r['epochs'].values()) for r in rows])
    print('  most usable transits at any trial distance: one %d, two %d, three %d, four or more %d (none %d)' % (
        (mx == 1).sum(), (mx == 2).sum(), (mx == 3).sum(), (mx >= 4).sum(), (mx == 0).sum()))
    e3 = np.array([r['epochs'].get(0.3, 0) for r in rows])
    print('  usable transits at the trial distance 0.3:  none %d, one %d, two %d, three %d, four or more %d' % (
        (e3 == 0).sum(), (e3 == 1).sum(), (e3 == 2).sum(), (e3 == 3).sum(), (e3 >= 4).sum()))
    print('  planets in which a lane reaches the threshold at a trial distance with at least N usable transits (limit = 3.0 / count)')
    for x in X:
        for fr in FR:
            s = '    swarm at %-3g f=%-4g%%:' % (x, 100 * fr)
            for need in NEEDS:
                n = sum(r['x%g_f%g_n%d' % (x, fr, need)] for r in rows)
                s += '   N=%s: %3d (%.2f%%)' % (need if need else 'any', n, 300.0 / max(n, 1))
            print(s)

    print('\nPART 2. Radius (point 4.1). The same %d planets, the paper\'s rule (four usable transits, margin of 30%%), from response.csv' % len(rows))
    tab = {r['koi']: r for r in csv.DictReader(open(os.path.join(HERE, 'extra', 'advocate', 'response.csv')))}
    rr = [dict(tab[p['koi']], prad=num(cat[p['koi']]['koi_prad']), conf=cat[p['koi']]['koi_disposition'] == 'CONFIRMED') for p in pls]
    ok = lambda r, x, f: r['fmin4_x%s' % x] != '' and float(r['fmin4_x%s' % x]) <= f * 1.0001
    print('  radius unknown: %d; median radius %.2f Earth' % (sum(not np.isfinite(r['prad']) for r in rr), np.nanmedian([r['prad'] for r in rr])))
    for lab, sel in (('below 1.5 Earth radii', lambda r: r['prad'] < 1.5), ('1.5 to 2.5', lambda r: 1.5 <= r['prad'] < 2.5), ('below 2.5', lambda r: r['prad'] < 2.5),
                     ('2.5 to 4', lambda r: 2.5 <= r['prad'] < 4), ('4 and above', lambda r: r['prad'] >= 4), ('2.5 and above', lambda r: r['prad'] >= 2.5),
                     ('below 4', lambda r: r['prad'] < 4), ('all', lambda r: True)):
        s = [r for r in rr if sel(r)]
        line = '  %-22s %3d planets (%3d confirmed) |' % (lab, len(s), sum(r['conf'] for r in s))
        for x in ('0.2', '0.3', '0.5'):
            n1, n2 = sum(ok(r, x, 1e-3) for r in s), sum(ok(r, x, 1e-2) for r in s)
            line += '  x=%s: f=0.1%% %3d (%.1f%%), f=1%% %3d (%.2f%%) |' % (x, n1, 300.0 / max(n1, 1), n2, 300.0 / max(n2, 1))
        print(line)

    print('\nPART 3. K01192.01 (point 4.2)')
    c = cat['K01192.01']
    P, t0, T = num(c['koi_period']), num(c['koi_time0bk']), num(c['koi_duration']) / 24
    print('  catalogue: period %.2f d, transit %.1f h, impact parameter %s, radius %s Earth, insolation %s, magnitude %s, %s' % (
        P, 24 * T, c['koi_impact'], c['koi_prad'], c['koi_insol'], c['koi_kepmag'], c['koi_disposition'].lower()))
    print('  its two transits in the data: day %.1f and day %.1f of the mission\'s count' % (t0, t0 + P))
    for x in (0.15, 0.3):
        ramp = T * (1 - x) / x
        print('  trial shape for a swarm at %.2f: ramps of %.2f d, whole brightening %.1f d (from %.2f d before mid-transit to %.2f d after)' % (x, ramp, T + 2 * ramp, T / 2 + ramp, T / 2 + ramp))
    for d, name in (('out', 'standard data'), ('out_sap', 'less processed data')):
        j = json.load(open(os.path.join(HERE, d, 'K01192.01.json')))
        print('  %s: score %.1f at trial distance %.2f' % (name, j['z'], j['f_best']))
        for p in j['per_f']:
            if p['bump_ppm'] is not None:
                print('     trial distance %.2f: %d usable transit(s), height %8.1f ppm (before %8.1f, after %8.1f), each transit: %s' % (
                    p['f'], p['epochs'], p['bump_ppm'], p['before_ppm'], p['after_ppm'], ', '.join('%.0f' % v for v in p['each_ppm'])))
    groups, dx = picture_gaps(os.path.join(HERE, 'out_look', 'K01192.01.png'))
    print('  the saved picture, left panel (standard data, trial distance 0.15; one pixel = %.3f d; binned averages, one per %.2f d):' % (dx, np.median([g2[0] - g1[0] for g1, g2 in zip(groups[:-1], groups[1:])])))
    cuts = [k for k in range(len(groups) - 1) if groups[k + 1][0] - groups[k][1] > 1.0]
    start = 0
    for k in cuts + [len(groups) - 1]:
        a, b = 0.5 * (groups[start][0] + groups[start][1]), 0.5 * (groups[k][0] + groups[k][1])
        print('     averages from %+6.2f d to %+6.2f d from mid-transit (day %.1f to %.1f of the mission\'s count)' % (a, b, t0 + a, t0 + b))
        if k < len(groups) - 1:
            a2 = 0.5 * (groups[k + 1][0] + groups[k + 1][1])
            print('        then none for %.1f d%s' % (a2 - b, ' (the transit itself, left out)' if b < 0 < a2 and a2 - b < 3 else ''))
        start = k + 1
    print('  (the heights in that panel are measured from a curve fitted to the last stretch only and carried back over two gaps, so only the times are used)')
