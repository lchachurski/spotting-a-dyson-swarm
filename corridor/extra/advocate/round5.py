#!/usr/bin/env python3
"""Checks for round 5, the last, of the debate on the corridor paper (2 December 2026). Saved tables and one saved picture only.

Part 1  Point 5.1: K02384.01, the highest score among the transits of the two samples with shorter periods. What the
        threshold of its sample rests on, whether the object would pass the search's own conditions, and its 19
        transits one by one.
Part 2  Point 5.2: the first transit of K05775.01 in the saved picture out_look/K05775.01_epochs.png (made on
        14 November 2026): what the less processed data and the standard data do around it.
Part 3  "Conceded too much, 2.5": what the size of the margin costs. Direct counts, as in round4.py.
Part 4  "Conceded too much, 1.1, 3.1 and 4.1": the limits for the 324 smaller temperate planets by swarm distance.

    ../flarestack/.venv/bin/python -B extra/advocate/round5.py        # about half a minute on 8 cores
"""
import csv, glob, json, os, sys
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import response as R
import search as S

X = (0.1, 0.2, 0.3, 0.5)
FR = (1e-3, 1e-2)
MARGINS = (1.0, 1.07, 1.17, 1.3)                 # none; the median, the 90% point and (rounded up) the largest of validate_response.py
SAMPLES = (('out_20to100', 'periods of 20 to 100 d'), ('out_cool_5to20', 'cool stars, 5 to 20 d'), ('out', 'long periods'))


def one(pl):
    out = dict(koi=pl['koi'])
    seed = int(pl['koi'][1:6]) + 7
    for x in X:
        r0, c = R.response(pl['period'], pl['T'], pl['hw'], x, pl['b'], exact=True, Tc=pl['Tc'])
        for fr in FR:
            out['z_x%g_f%g' % (x, fr)] = float(R.found(pl, r0, c, 1e6 * fr * (1 - x) ** 2, seed, R.NEED))
    out['thr'] = pl['thr']
    return out


def runs(mask):
    idx = np.flatnonzero(mask)
    if not len(idx):
        return []
    return [float(g.mean()) for g in np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1)]


def read_panel(path, k, xlab, ylab):
    """The points of panel k (0 = top) of a picture with three panels, on the picture's own axes."""
    import matplotlib.image as mi
    from scipy import ndimage
    a = mi.imread(path)[..., :3] * 255
    dark = (a < 90).all(axis=2)
    rows = runs(dark.sum(axis=1) > 0.6 * a.shape[1]); cols = runs(dark.sum(axis=0) > 0.45 * a.shape[0])
    assert len(rows) == 6 and len(cols) == 2, (rows, cols)
    top, bot, left, right = int(round(rows[2 * k])), int(round(rows[2 * k + 1])), int(round(cols[0])), int(round(cols[1]))
    ink = (a < 140).all(axis=2)
    xt = [v + left - 2 for v in runs(ink[bot + 1, left - 2:right + 3])]; yt = [v + top - 2 for v in runs(ink[top - 2:bot + 3, left - 1])]
    assert len(xt) == len(xlab) and len(yt) == len(ylab), (xt, yt)
    px = np.polyfit(xt, xlab, 1); py = np.polyfit(yt, ylab, 1)
    out = {}
    for name, m in (('less processed', (a[..., 0] > 150) & (a[..., 1] < 150) & (a[..., 2] < 110)), ('standard', (a[..., 2] > 140) & (a[..., 0] < 110))):
        m = m.copy(); m[:top + 1] = False; m[bot:] = False; m[:, :left + 1] = False; m[:, right:] = False
        m[:int(np.polyval(np.polyfit(ylab, yt, 1), 4500))] &= (np.arange(a.shape[1]) < 0.72 * a.shape[1])[None, :]      # the legend, top right, above +4,500 ppm
        lab, n = ndimage.label(m)
        cen = ndimage.center_of_mass(m, lab, range(1, n + 1))
        out[name] = np.array(sorted((float(np.polyval(px, c[1])), float(np.polyval(py, c[0]))) for c in cen))
    return out, abs(px[0]), abs(py[0])


if __name__ == '__main__':
    cat = {r['kepoi_name']: r for r in csv.DictReader(open(os.path.join(HERE, 'data_catalogs', 'koi_cumulative.csv')))}
    num = R.num

    print('PART 1. K02384.01 (point 5.1)')
    for d, name in SAMPLES:
        st = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(HERE, d, 'K*.json')))]
        st = [s for s in st if s.get('z') is not None and np.isfinite(s['z'])]
        zc = sorted([s['z_chance'] for s in st if s.get('z_chance') is not None], reverse=True)
        z = sorted([(s['z'], s['koi']) for s in st], reverse=True)
        thr = max(5.0, zc[0] + 0.5)
        print('  %-22s %4d planets; threshold %.2f = highest control %.2f + 0.5 (floor 5.0); controls next: %s; highest transit scores: %s' % (
            name + ':', len(st), thr, zc[0], ', '.join('%.2f' % v for v in zc[1:4]), ', '.join('%.2f %s' % v for v in z[:3])))
        if d == 'out_20to100':
            mid = st; thr_mid = thr; zc_mid = zc
            print('     threshold if the highest control is left out: %.2f; controls at 5.04 or above: %d; transit scores at 3.1 or above: %d, controls at 3.1 or above: %d' % (
                max(5.0, zc[1] + 0.5), sum(v >= 5.04 for v in zc), sum(v[0] >= 3.1 for v in z), sum(v >= 3.1 for v in zc)))
            top = max((s for s in st if s.get('z_chance') is not None), key=lambda s: s['z_chance'])
            print('     the highest control belongs to %s (its own transit score %.2f)' % (top['koi'], top['z']))
    s = next(s for s in mid if s['koi'] == 'K02384.01'); c = cat['K02384.01']
    p = next(p for p in s['per_f'] if abs(p['f'] - s['f_best']) < 1e-9); e = np.array(p['each_ppm'])
    print('  catalogue: %s, period %.2f d, transit %.2f h, depth %s ppm, radius %s Earth, impact parameter %s, insolation %s, star %s K and %s solar radii, magnitude %s' % (
        c['koi_disposition'].lower(), num(c['koi_period']), num(c['koi_duration']), c['koi_depth'], c['koi_prad'], c['koi_impact'], c['koi_insol'], c['koi_steff'], c['koi_srad'], c['koi_kepmag']))
    print('  saved: score %.2f at trial distance %.2f, height %.1f ppm, noise %.1f ppm, %d usable transits; before %.1f, after %.1f; early half %.1f, late half %.1f' % (
        s['z'], s['f_best'], p['bump_ppm'], p['noise_ppm'], p['epochs'], s['before_ppm'], s['after_ppm'], s['early_ppm'], s['late_ppm']))
    print('  the search\'s own verdict at its threshold of %.2f: "%s"; at a threshold of 5.00: "%s"' % (thr_mid, S.verdict(s, thr_mid), S.verdict(s, 5.0)))
    print('  its transits (ppm): %s' % ' '.join('%.0f' % v for v in e))
    k = int(e.argmax()); o = np.delete(e, k)
    print('  highest: transit %d of %d, %.0f ppm; the other %d: mean %.1f, median %.1f, scatter %.1f, mean over its error %.1f; positive %d of %d' % (
        k + 1, len(e), e[k], len(o), o.mean(), np.median(o), o.std(ddof=1), o.mean() / (o.std(ddof=1) / len(o) ** .5), (o > 0).sum(), len(o)))
    w = (p['bump_ppm'] * len(e) - e.sum()) / (e[k] - p['bump_ppm']) if False else None
    r = (o.sum() - p['bump_ppm'] * len(o)) / (p['bump_ppm'] - e[k])          # weight of the highest transit, in units of the others' mean weight
    print('  the saved height is a weighted mean: it equals the plain mean if the highest transit has %.2f of an average weight;' % r)
    print('  without that transit: height about %.0f ppm, noise about %.1f ppm, score about %.1f' % (o.mean(), p['noise_ppm'] * ((len(o) + r) / len(o)) ** .5, o.mean() / (p['noise_ppm'] * ((len(o) + r) / len(o)) ** .5)))
    for q in s['per_f']:
        if q['bump_ppm'] is not None:
            ee = np.array(q['each_ppm'])
            print('     trial distance %.2f: score %.2f, height %.1f ppm, %d transits, highest single transit %.0f ppm, the others average %.0f' % (q['f'], q['z'], q['bump_ppm'], q['epochs'], ee.max(), np.delete(ee, ee.argmax()).mean()))

    print('\nPART 2. The first transit of K05775.01 in the saved picture (point 5.2)')
    for koi in ('K05775.01', 'K05896.01'):
        c = cat[koi]
        print('  %s: %s, period %.3f d, first transit at day %.2f, transit %.1f h, depth %s ppm, star %s, magnitude %s' % (
            koi, c['koi_disposition'].lower(), num(c['koi_period']), num(c['koi_time0bk']), num(c['koi_duration']), c['koi_depth'], c['kepid'], c['koi_kepmag']))
    pts, dx, dy = read_panel(os.path.join(HERE, 'out_look', 'K05775.01_epochs.png'), 0, [-3, -2, -1, 0, 1, 2, 3], [6000, 4000, 2000, 0, -2000])
    t0 = num(cat['K05775.01']['koi_time0bk'])
    print('  top panel (transit at day %.1f); one pixel = %.3f d, %.0f ppm; points read: %d less processed, %d standard' % (t0, dx, dy, len(pts['less processed']), len(pts['standard'])))
    print('  mean of the points in ppm (number of points), by time from mid-transit:')
    for a, b in ((-3.4, -2.5), (-2.5, -1.5), (-1.5, -1.0), (-1.0, -0.3), (0.3, 1.0), (1.0, 1.5), (1.5, 2.5), (2.5, 3.4)):
        line = '     %+.1f to %+.1f d (day %.1f to %.1f):' % (a, b, t0 + a, t0 + b)
        for name in ('less processed', 'standard'):
            q = pts[name]; m = (q[:, 0] >= a) & (q[:, 0] < b)
            line += '   %s %+6.0f (%d)' % (name, q[m, 1].mean() if m.any() else np.nan, m.sum())
        print(line)
    q = pts['less processed']
    for a in np.arange(-1.8, -1.0, 0.1):
        m = (q[:, 0] >= a) & (q[:, 0] < a + 0.1)
        if m.any():
            print('        less processed, %+.1f to %+.1f d: %+6.0f ppm (%d points)' % (a, a + 0.1, q[m, 1].mean(), m.sum()))

    print('\nPART 3. The margin ("conceded too much", 2.5). Planets that receive 0.2 to 5 times the Earth\'s light, rule of four usable transits')
    pls = [p for p in R.planets() if 0.2 <= num(cat[p['koi']]['koi_insol']) <= 5]
    with Pool(8) as pool:
        rows = pool.map(one, pls, chunksize=8)
    small = np.array([num(cat[p['koi']]['koi_prad']) < 2.5 for p in pls])
    for lab, sel in (('all %d' % len(rows), np.ones(len(rows), bool)), ('the %d below 2.5 Earth radii' % small.sum(), small)):
        print('  %s: planets in which a lane reaches margin x threshold (limit = 3.0 / count)' % lab)
        for x in X:
            for fr in FR:
                line = '    swarm at %-3g f=%-4g%%:' % (x, 100 * fr)
                for m in MARGINS:
                    n = sum(r['z_x%g_f%g' % (x, fr)] >= m * r['thr'] for r, k in zip(rows, sel) if k)
                    line += '   margin %3.0f%%: %3d (%.2f%%)' % (100 * (m - 1), n, 300.0 / max(n, 1))
                print(line)

    print('\nPART 4. The 324 smaller temperate planets by swarm distance, the paper\'s rule and margin, from response.csv')
    tab = {r['koi']: r for r in csv.DictReader(open(os.path.join(HERE, 'extra', 'advocate', 'response.csv')))}
    ok = lambda r, x, f: r['fmin4_x%s' % x] != '' and float(r['fmin4_x%s' % x]) <= f * 1.0001
    for lab, sel in (('all 602', lambda p: True), ('below 2.5 Earth radii', lambda p: num(cat[p['koi']]['koi_prad']) < 2.5)):
        ss = [tab[p['koi']] for p in pls if sel(p)]
        line = '  %-22s %3d planets |' % (lab, len(ss))
        for x in ('0.1', '0.2', '0.3', '0.5'):
            n1, n2 = sum(ok(r, x, 1e-3) for r in ss), sum(ok(r, x, 1e-2) for r in ss)
            line += '  x=%s: f=0.1%% %3d (%.1f%%), f=1%% %3d (%.2f%%) |' % (x, n1, 300.0 / max(n1, 1), n2, 300.0 / max(n2, 1))
        print(line)
