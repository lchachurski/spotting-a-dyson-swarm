#!/usr/bin/env python3
"""Limits and side checks from the response table (debate of 29 and 30 November 2026, points 1.1, 1.3, 1.4, 1.6, 2.1, 2.2, 2.3, 2.5).
Run from corridor/ after response.py:  ../flarestack/.venv/bin/python extra/advocate/limits.py
"""
import csv, json, os
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUNS = [('out', 'P > 100 d'), ('out_20to100', 'P = 20-100 d'), ('out_cool_5to20', 'cool stars, P = 5-20 d')]
MARGIN = 1.3           # the response model against the tool's full analysis on made-up light curves: see validate_response.py


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return np.nan


cat = {r['kepoi_name']: r for r in csv.DictReader(open(os.path.join(HERE, 'data_catalogs', 'koi_cumulative.csv')))}
rows = list(csv.DictReader(open(os.path.join(HERE, 'extra', 'advocate', 'response.csv'))))
for r in rows:
    c = cat[r['koi']]
    r['insol'], r['conf'], r['prad'], r['bcat'] = num(c['koi_insol']), c['koi_disposition'] == 'CONFIRMED', num(c['koi_prad']), num(c['koi_impact'])
    r['T'], r['P'] = num(c['koi_duration']) / 24, num(c['koi_period'])
def ok(r, x, f, m=MARGIN, four=True):
    """Would the search have flagged a lane? With the margin: from the smallest lane that reaches the threshold (one set of
    draws); four: at a trial distance where the planet has four usable transits or more, which the search's third condition
    needs (point 2.1). Without the margin: from z at that f, whatever the number of transits."""
    if m == MARGIN:
        k = ('fmin4_x%s' if four else 'fmin_x%s') % x
        return r[k] != '' and float(r[k]) <= float(f) * 1.0001
    return float(r['z_x%s_f%s' % (x, f)]) >= m * float(r['thr'])
XS, FS = ('0.05', '0.1', '0.2', '0.3', '0.5'), ('0.0003', '0.001', '0.01', '0.1')

print('planets in which the search would have flagged a lane: threshold reached with a margin of 30%, at a trial distance with four usable transits or more')
print('(in brackets: the threshold reached whatever the number of transits; the same without the margin; then the first count of the paper)')
for run, title in RUNS:
    rr = [r for r in rows if r['run'] == run]
    print('%s: %d planets' % (title, len(rr)))
    for x in XS:
        s = '  swarm at %-4s ' % x
        for f in FS:
            old = '' if x not in ('0.2', '0.3', '0.5') or f == '0.1' else ', %d' % sum(str(r['old_x%s_f%s' % (x, f)]) == '1' for r in rr)
            s += 'f=%g%%: %4d (%d, %d%s)   ' % (100 * float(f), sum(ok(r, x, f) for r in rr), sum(ok(r, x, f, four=False) for r in rr), sum(ok(r, x, f, 1.0) for r in rr), old)
        print(s)
print('\nall samples together, with the margin')
for x in XS:
    print('  swarm at %-4s ' % x + '   '.join('f=%g%%: %4d planets, limit %.2f%%' % (100 * float(f), sum(ok(r, x, f) for r in rows), 300.0 / max(1, sum(ok(r, x, f) for r in rows))) for f in ('0.001', '0.01')))

print('\n1.1 and 2.1 planets that receive 0.2 to 5 times the Earth\'s light, with the margin and four usable transits (in brackets: whatever the number of transits)')
temp = lambda r: 0.2 <= r['insol'] <= 5
for name, sel in (('all temperate', temp), ('temperate, confirmed', lambda r: temp(r) and r['conf']), ('temperate, radius below 1.5 Earth', lambda r: temp(r) and r['prad'] < 1.5),
                  ('not temperate (above 5)', lambda r: r['insol'] > 5)):
    rr = [r for r in rows if sel(r)]
    print('  %-34s %4d planets | ' % (name, len(rr)) + '   '.join('x=%s f=%g%%: %3d, limit %.2f%% (%d, %.2f%%)' % (x, 100 * float(f), sum(ok(r, x, f) for r in rr), 300.0 / max(1, sum(ok(r, x, f) for r in rr)),
                                                                                                              sum(ok(r, x, f, four=False) for r in rr), 300.0 / max(1, sum(ok(r, x, f, four=False) for r in rr)))
                                                                    for x in ('0.2', '0.3') for f in ('0.0003', '0.001', '0.01')))
rr = [r for r in rows if temp(r)]
print('  temperate planets with fewer than four usable transits at every trial distance: %d of %d (P > 100 d: %d of %d)' % (
    sum(int(r['max_epochs']) < 4 for r in rr), len(rr), sum(int(r['max_epochs']) < 4 for r in rr if r['run'] == 'out'), sum(r['run'] == 'out' for r in rr)))

print('\n1.3 and 2.5 ceilings: planets in which no lane, however deep, reaches the threshold (with the margin, whatever the number of transits), and why')
for run, title in RUNS:
    rr = [r for r in rows if r['run'] == run]
    for x in XS:
        ce = [r for r in rr if r['fmin_x%s' % x] == '']
        nostat = sum(int(r['nostat_x%s' % x]) for r in ce); contam = sum(int(r['contam_x%s' % x]) > 29 and not int(r['nostat_x%s' % x]) for r in ce)
        print('  %-24s x=%-4s %2d of %d; no statistic at the nearest trial distance (ramps behind the mask): %d; most comparison phases see the lane: %d; other: %d' % (
            title, x, len(ce), len(rr), nostat, contam, len(ce) - nostat - contam))
print('  centre-on-disc time over the catalogue\'s transit length: median %.3f; shorter by more than 10%% for %d of %d planets' % (
    np.median([float(r['tc_over_t']) for r in rows]), sum(float(r['tc_over_t']) < 0.9 for r in rows), len(rows)))
print('  planets with more than half of the 59 comparison phases seeing the lane: ' + '; '.join('%s: %s' % (title, ', '.join('x=%s %d' % (x, sum(int(r['contam_x%s' % x]) > 29 for r in rows if r['run'] == run)) for x in XS)) for run, title in RUNS))

print('\n1.6 how long the whole brightening lasts once the impact parameter is taken into account (planets with P > 100 d)')
rr = [r for r in rows if r['run'] == 'out']
for x in (0.15, 0.3, 0.5):
    tot0, tot = [], []
    for r in rr:
        b = min(max(r['bcat'], 0), 0.95) if np.isfinite(r['bcat']) else 0.0
        g = (np.sqrt(((2 - x) / x) ** 2 - b * b) / np.sqrt(1 - b * b) - 1) / 2
        tot0.append(r['T'] * (2 - x) / x); tot.append(r['T'] * (1 + 2 * g))
    tot0, tot = np.array(tot0), np.array(tot)
    print('  swarm at %.2f: central transit assumed: median %.1f d, longer than 10 d: %d; with the catalogue impact parameter: median %.1f d, longer than 10 d: %d, longer than 21 d: %d' % (
        x, np.median(tot0), (tot0 > 10).sum(), np.median(tot), (tot > 10).sum(), (tot > 21).sum()))
b = np.array([r['bcat'] for r in rows])
print('  impact parameter above 0.7: %s' % ', '.join('%s %d of %d' % (title, sum(r['bcat'] > 0.7 for r in rows if r['run'] == run), sum(r['run'] == run for r in rows)) for run, title in RUNS))

print('\n1.4 reach of the population test, and a permutation test of the subset the advocate named')
js = {}
for run, title in RUNS:
    for r in rows:
        if r['run'] == run:
            js[r['koi']] = {p['f']: p for p in json.load(open(os.path.join(HERE, run, r['koi'] + '.json')))['per_f']}
for run, title in RUNS:
    g = [49.0 / js[r['koi']][0.3]['noise_ppm'] for r in rows if r['run'] == run and js[r['koi']][0.3].get('noise_ppm')]
    z = np.array([js[r['koi']][0.3]['z'] for r in rows if r['run'] == run and js[r['koi']][0.3].get('z') is not None])
    err = z.std(ddof=1) / np.sqrt(len(z))
    print('  %-24s a lane of f = 0.01%% at x = 0.3 (49 ppm) raises z by %.2f on average; error of the mean z %.3f; so lanes of that size at more than %.0f%% of the planets would lift the mean by two errors' % (
        title, np.mean(g), err, 100 * 2 * err / np.mean(g)))
sub = [r for r in rows if r['run'] == 'out' and r['conf'] and temp(r)]
xs = (0.15, 0.2, 0.3, 0.4, 0.5)
Z = np.array([[js[r['koi']][x].get('z') if js[r['koi']][x].get('z') is not None else np.nan for x in xs] for r in sub], float)
Zc = np.array([[js[r['koi']][x].get('z_chance') if js[r['koi']][x].get('z_chance') is not None else np.nan for x in xs] for r in sub], float)
stat = lambda a, c: np.nanmax(np.nanmean(a, 0) - np.nanmean(c, 0))
obs = stat(Z, Zc)
rng = np.random.default_rng(11); n = 20000; hit = 0
for _ in range(n):
    sw = rng.random(len(sub)) < 0.5
    a = np.where(sw[:, None], Zc, Z); c = np.where(sw[:, None], Z, Zc)
    hit += stat(a, c) >= obs
print('  subset: %d confirmed planets with P > 100 d and insolation 0.2 to 5; largest difference of the means (transits minus control) over the five distances: %.2f' % (len(sub), obs))
print('  swapping transit and control at random, planet by planet, gives a difference this large in %.2f%% of %d trials (for this subset alone, all five distances counted)' % (100 * hit / n, n))
# the same excess, split
for x in (0.15, 0.2):
    k = xs.index(x)
    zz = Z[:, k]; order = np.argsort(-zz)
    print('  x=%.2f: mean z %.3f; without the three highest %.3f; median %.2f; before-ramp and after-ramp heights over the noise: %.2f and %.2f (mean)' % (
        x, np.nanmean(zz), np.nanmean(np.delete(zz, order[:3])), np.nanmedian(zz),
        np.nanmean([js[r['koi']][x]['before_ppm'] / js[r['koi']][x]['noise_ppm'] for r in sub if js[r['koi']][x].get('before_ppm') is not None and js[r['koi']][x].get('noise_ppm')]),
        np.nanmean([js[r['koi']][x]['after_ppm'] / js[r['koi']][x]['noise_ppm'] for r in sub if js[r['koi']][x].get('after_ppm') is not None and js[r['koi']][x].get('noise_ppm')])))
for name, sel in (('temperate confirmed, P = 20-100 d', lambda r: r['run'] == 'out_20to100' and r['conf'] and temp(r)), ('temperate, not confirmed, P > 100 d', lambda r: r['run'] == 'out' and not r['conf'] and temp(r)),
                  ('temperate confirmed, cool stars', lambda r: r['run'] == 'out_cool_5to20' and r['conf'] and temp(r))):
    ss = [r for r in rows if sel(r)]
    if len(ss) < 5:
        print('  %s: %d planets' % (name, len(ss))); continue
    a = np.array([js[r['koi']][0.15].get('z') for r in ss if js[r['koi']][0.15].get('z') is not None], float); c = np.array([js[r['koi']][0.15].get('z_chance') for r in ss if js[r['koi']][0.15].get('z_chance') is not None], float)
    print('  %s (%d planets), x=0.15: transits %+.2f +- %.2f, control %+.2f +- %.2f' % (name, len(ss), a.mean(), a.std(ddof=1) / np.sqrt(len(a)), c.mean(), c.std(ddof=1) / np.sqrt(len(c))))


print('\n2.2 the same excess with the choice among subsets counted: the largest of all subset-distance differences under random swaps (the advocate\'s test)')
allrows = []
for run, title in RUNS:
    for r in rows:
        if r['run'] == run:
            allrows.append(r)
ZA = np.array([[js[r['koi']][x].get('z') if js[r['koi']][x].get('z') is not None else np.nan for x in xs] for r in allrows], float)
ZC = np.array([[js[r['koi']][x].get('z_chance') if js[r['koi']][x].get('z_chance') is not None else np.nan for x in xs] for r in allrows], float)
masks, names = [], []
for run, title in RUNS:
    for cn, cf in (('confirmed', lambda r: r['conf']), ('all', lambda r: True)):
        for iname, isel in (('0.2-5', temp), ('above 5', lambda r: r['insol'] > 5), ('any', lambda r: True)):
            masks.append(np.array([r['run'] == run and cf(r) and isel(r) for r in allrows])); names.append('%s, %s, %s' % (title, cn, iname))


def scan(Za, Zb):
    best, where, allv = -np.inf, None, []
    for m, nm in zip(masks, names):
        for k, x in enumerate(xs):
            a, c = Za[m, k], Zb[m, k]; a, c = a[np.isfinite(a)], c[np.isfinite(c)]
            if len(a) < 30:
                continue
            d = (a.mean() - c.mean()) / np.hypot(a.std(ddof=1) / np.sqrt(len(a)), c.std(ddof=1) / np.sqrt(len(c)))
            allv.append(d)
            if d > best:
                best, where = d, (nm, x, len(a))
    return best, where, np.array(allv)


obs, where, allv = scan(ZA, ZC)
print('  seen: the largest difference is %.2f errors, at %s; %d subsets, %d combinations with 30 planets or more; beyond +2 errors: %d; most negative %.2f' % (obs, where, len(masks), len(allv), (allv > 2).sum(), allv.min()))
rng = np.random.default_rng(5); n = 4000; hit = hit_abs = 0; mx = []
for _ in range(n):
    sw = rng.random(len(allrows)) < 0.5
    b_, _, v = scan(np.where(sw[:, None], ZC, ZA), np.where(sw[:, None], ZA, ZC)); mx.append(b_)
    hit += b_ >= obs; hit_abs += np.abs(v).max() >= obs
print('  random swaps of transit and control, planet by planet, over all %d planets: the largest of the %d differences is %.2f errors or more in %.1f%% of %d trials (either sign: %.1f%%); median largest %.2f' % (
    len(allrows), len(allv), obs, 100 * hit / n, n, 100 * hit_abs / n, np.median(mx)))

print('\n2.3 the subset of %d from what is on disk (x = 0.15): size, quiet against noisy stars, transit to transit, other planets of the same stars' % len(sub))
X = 0.15
have = [r for r in sub if js[r['koi']][X].get('z') is not None]
P_ = [js[r['koi']][X] for r in have]
noise = np.array([p['noise_ppm'] for p in P_]); z = np.array([p['z'] for p in P_]); zc = np.array([p['z_chance'] for p in P_])
h = np.array([p['bump_ppm'] - p['centre_ppm'] for p in P_]); hc = zc * noise
ms = lambda v: '%+.2f +- %.2f (%d planets, %d positive)' % (np.mean(v), np.std(v, ddof=1) / np.sqrt(len(v)), len(v), int((np.array(v) > 0).sum()))
w = 1 / noise ** 2
print('  size: weighted mean height %+.1f +- %.1f ppm at the transits, %+.1f +- %.1f ppm at the control; as a lane at 0.15 that is f = %.4f%% of the light' % (
    (w * h).sum() / w.sum(), 1 / np.sqrt(w.sum()), (w * hc).sum() / w.sum(), 1 / np.sqrt(w.sum()), 100 * 1e-6 * (w * h).sum() / w.sum() / (1 - X) ** 2))
med = np.median(noise)
for lab, m in (('quiet half (noise below %.0f ppm)' % med, noise <= med), ('noisy half', noise > med)):
    ww = 1 / noise[m] ** 2
    print('  %-34s z at the transits %s, at the control %s; weighted mean height %+.1f +- %.1f ppm (control %+.1f)' % (lab, ms(z[m]), ms(zc[m]), (ww * h[m]).sum() / ww.sum(), 1 / np.sqrt(ww.sum()), (ww * hc[m]).sum() / ww.sum()))
print('  correlation of z with 1/noise: %+.2f at the transits, %+.2f at the control (lanes of one depth predict a positive one; one error about %.2f)' % (np.corrcoef(1 / noise, z)[0, 1], np.corrcoef(1 / noise, zc)[0, 1], 1 / np.sqrt(len(z))))
rng = np.random.default_rng(4); Hd = float((w * (h - hc)).sum() / w.sum()); cs = []
for _ in range(4000):
    cs.append(np.corrcoef(1 / noise, np.std(zc) * rng.standard_normal(len(noise)) + Hd / noise)[0, 1])
print('     if every planet had a lane of the same height (%.0f ppm, the weighted mean difference), that correlation would be %+.2f +- %.2f' % (Hd, np.mean(cs), np.std(cs)))
o, e = [], []
for p in P_:
    ep = np.array(p['each_ppm'], float) - p['centre_ppm']
    if len(ep) >= 4:
        s1 = p['noise_ppm'] * np.sqrt(len(ep))
        o.append(ep[0::2].mean() / (s1 / np.sqrt(len(ep[0::2])))); e.append(ep[1::2].mean() / (s1 / np.sqrt(len(ep[1::2]))))
o, e = np.array(o), np.array(e)
print('  transit to transit: odd against even transits, %d planets with four or more: correlation %+.2f (chance alone 0 +- %.2f); means %+.2f and %+.2f of the half\'s noise' % (len(o), np.corrcoef(o, e)[0, 1], 1 / np.sqrt(len(o)), o.mean(), e.mean()))
# what the correlation would be if the whole excess sat in a share q of the planets (simulation with unit noise per half)
rng = np.random.default_rng(3); excess = float(np.mean(z) - np.mean(zc))
for q in (0.1, 0.25, 1.0):
    cs = []
    for _ in range(2000):
        on = rng.random(len(o)) < q
        half = on * (excess / q) / np.sqrt(2)                       # a planet's score splits over its two halves
        cs.append(np.corrcoef(half + rng.standard_normal(len(o)), half + rng.standard_normal(len(o)))[0, 1])
    print('     if the excess of %.2f sat in %3.0f%% of the planets, the correlation would be %+.2f +- %.2f' % (excess, 100 * q, np.mean(cs), np.std(cs)))
ids = {cat[r['koi']]['kepid'] for r in sub}; own = {r['koi'] for r in sub}
sib = [r for r in rows if cat[r['koi']]['kepid'] in ids and r['koi'] not in own]
a = [js[r['koi']][X]['z'] for r in sib if js[r['koi']][X].get('z') is not None]; c = [js[r['koi']][X]['z_chance'] for r in sib if js[r['koi']][X].get('z_chance') is not None]
print('  other planets of the same stars that were searched: transits %s; control %s' % (ms(a), ms(c)))
nlisted = lambda r: sum(1 for c_ in cat.values() if c_['kepid'] == cat[r['koi']]['kepid'] and c_['koi_disposition'] in ('CONFIRMED', 'CANDIDATE'))
single = [r for r in have if nlisted(r) == 1]; multi = [r for r in have if nlisted(r) > 1]
for lab, ss in (('the only listed planet of its star', single), ('star with other listed planets', multi)):
    print('  %-36s transits %s; control %s' % (lab, ms([js[r['koi']][X]['z'] for r in ss]), ms([js[r['koi']][X]['z_chance'] for r in ss])))

print('\n3.1 the temperate planets at every swarm distance of the table, not only at 0.3 (round 3, 1 December 2026)')
rr = [r for r in rows if temp(r)]
for x in XS:
    n = [sum(ok(r, x, f) for r in rr) for f in ('0.0003', '0.001', '0.01')]
    print('  swarm at %-4s f=0.03%%: %3d   f=0.1%%: %3d (limit %.1f%%)   f=1%%: %3d (limit %.2f%%)' % (x, n[0], n[1], 300.0 / max(1, n[1]), n[2], 300.0 / max(1, n[2])))
core = ('0.1', '0.2', '0.3', '0.5')
for f in ('0.001', '0.01'):
    n = sum(all(ok(r, x, f) for x in core) for r in rr); m = sum(any(ok(r, x, f) for x in core) for r in rr)
    print('  f=%g%%: flagged at every one of the distances 0.1, 0.2, 0.3, 0.5: %d of %d (limit %.1f%%); at one of them or more: %d' % (100 * float(f), n, len(rr), 300.0 / max(1, n), m))
for x in ('0.1', '0.2', '0.3'):
    print('  swarm at %s: confirmed temperate %s; smaller than 1.5 Earths %s' % (x, ', '.join('f=%g%%: %d' % (100 * float(f), sum(ok(r, x, f) for r in rr if r['conf'])) for f in ('0.001', '0.01')),
                                                                            ', '.join('f=%g%%: %d' % (100 * float(f), sum(ok(r, x, f) for r in rr if r['prad'] < 1.5)) for f in ('0.001', '0.01'))))

print('\n3.2 the planets that are temperate, smaller than 1.5 Earths and confirmed, together and one by one')
ss = [r for r in rr if r['prad'] < 1.5 and r['conf']]
hot = [r for r in ss if num(cat[r['koi']]['koi_steff']) >= 5000]
for x in ('0.2', '0.3'):
    n1, n2 = sum(ok(r, x, '0.001') for r in ss), sum(ok(r, x, '0.01') for r in ss)
    print('  %d planets; swarm at %s: f=0.1%%: %d (limit %.0f%%; exact for none in %d: %.0f%%)   f=1%%: %d (limit %.0f%%; exact %.0f%%)' % (
        len(ss), x, n1, 300.0 / max(1, n1), n1, 100 * (1 - 0.05 ** (1.0 / max(1, n1))), n2, 300.0 / max(1, n2), 100 * (1 - 0.05 ** (1.0 / max(1, n2)))))
print('  of them around stars of 5,000 K or hotter: %d (flagged at 0.3: f=0.1%%: %d, f=1%%: %d)' % (len(hot), sum(ok(r, '0.3', '0.001') for r in hot), sum(ok(r, '0.3', '0.01') for r in hot)))
print('  one by one: the smallest share of light blocked at which the search would have flagged the lane (swarm at 0.3 and at 0.2); "never" = at no depth')
for r in sorted(ss, key=lambda r: r['insol']):
    c = cat[r['koi']]
    print('    %-10s %-14s P=%6.1f d  radius %.2f  light %.2f  star %4.0f K  mag %.1f  transits used (most) %2d   at 0.3: %-8s at 0.2: %s' % (
        r['koi'], c['kepler_name'] or '-', r['P'], r['prad'], r['insol'], num(c['koi_steff']), num(c['koi_kepmag']), int(r['max_epochs']),
        ('%.3f%%' % (100 * float(r['fmin4_x0.3']))) if r['fmin4_x0.3'] else 'never', ('%.3f%%' % (100 * float(r['fmin4_x0.2']))) if r['fmin4_x0.2'] else 'never'))
