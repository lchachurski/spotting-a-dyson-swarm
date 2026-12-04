#!/usr/bin/env python3
"""Checks made when the paper on idea 2 was argued from the idea's side (29 November 2026), points 1.1, 1.2, 1.4.
Saved tables only. Run from corridor/:  ../flarestack/.venv/bin/python extra/advocate/subsets.py
"""
import csv, glob, json, os
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUNS = [('out', 'P > 100 d'), ('out_20to100', 'P = 20-100 d'), ('out_cool_5to20', 'cool stars, P = 5-20 d')]


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return np.nan


cat = {r['kepoi_name']: r for r in csv.DictReader(open(os.path.join(HERE, 'data_catalogs', 'koi_cumulative.csv')))}
rows = []
for run, title in RUNS:
    for r in csv.DictReader(open(os.path.join(HERE, run, 'search.csv'))):
        c = cat[r['koi']]
        j = json.load(open(os.path.join(HERE, run, r['koi'] + '.json')))
        rows.append(dict(run=run, koi=r['koi'], conf=c['koi_disposition'] == 'CONFIRMED', insol=num(c['koi_insol']), prad=num(c['koi_prad']), teff=num(c['koi_steff']),
                         b=num(c['koi_impact']), period=num(r['period_d']), found03=num(r['found_f03_ppm']), per_f={p['f']: p for p in j['per_f']}))
top = (1 - 0.3) ** 2
print('planets with a statistic: %d' % len(rows))


def limits(sel, name):
    v = np.array([r['found03'] for r in rows if sel(r) and np.isfinite(r['found03'])])
    n1, n2 = int((v <= 1000 * top).sum()), int((v <= 10000 * top).sum())
    print('  %-58s %4d with a statistic at x=0.3; lane would reach the threshold: f=0.1%%: %4d (limit %.2f%%)   f=1%%: %4d (limit %.2f%%)' % (
        name, len(v), n1, 300.0 / max(n1, 1), n2, 300.0 / max(n2, 1)))


print('\n1.1 the limit over all planets, and over the planets where the idea expects a lane (insolation 0.2 to 5 times the Earth\'s)')
temp = lambda r: 0.2 <= r['insol'] <= 5
limits(lambda r: True, 'all')
limits(lambda r: r['insol'] > 5, 'insolation above 5')
limits(temp, 'insolation 0.2 to 5')
limits(lambda r: temp(r) and r['conf'], 'insolation 0.2 to 5, confirmed')
limits(lambda r: temp(r) and r['prad'] < 1.5, 'insolation 0.2 to 5, radius below 1.5 Earth')
limits(lambda r: temp(r) and r['prad'] < 2.5, 'insolation 0.2 to 5, radius below 2.5 Earth')
ins = np.array([r['insol'] for r in rows if np.isfinite(r['found03']) and r['found03'] <= 1000 * top])
print('  of the planets that would reach the threshold at f=0.1%%: median insolation %.0f; above 5: %d; 0.2 to 5: %d; below 0.2: %d; unknown: %d' % (
    np.nanmedian(ins), (ins > 5).sum(), ((ins >= 0.2) & (ins <= 5)).sum(), (ins < 0.2).sum(), np.isnan(ins).sum()))
print('  planets with a statistic and insolation 0.2 to 5: %d' % sum(temp(r) for r in rows))

print('\n1.2 what Kepler\'s list holds')
live = [c for c in cat.values() if c['koi_disposition'] in ('CONFIRMED', 'CANDIDATE')]
t5 = [c for c in live if 0.2 <= num(c['koi_insol']) <= 5]
small = [c for c in t5 if num(c['koi_prad']) < 1.5 and num(c['koi_steff']) >= 5000]
print('  confirmed or candidate entries: %d; insolation 0.2 to 5: %d (median radius %.1f Earth)' % (len(live), len(t5), np.nanmedian([num(c['koi_prad']) for c in t5])))
print('  of those, radius below 1.5 Earth and star of 5000 K or hotter: %d (confirmed: %d)' % (len(small), sum(c['koi_disposition'] == 'CONFIRMED' for c in small)))

print('\n1.4 the mean statistic of all planets, by trial distance (transits; control phase)')


def mean_z(sel, x, key='z'):
    v = np.array([r['per_f'][x][key] for r in rows if sel(r) and x in r['per_f'] and r['per_f'][x].get(key) is not None], float)
    return v.mean(), v.std(ddof=1) / np.sqrt(len(v)), len(v), int((v > 0).sum())


leak = set(r['koi'] for r in rows if any(p.get('z') is not None and p['z'] < -4 for p in r['per_f'].values()))
print('  planets with z below -4 at some trial distance (dip reaches beyond the mask): %d  (%s)' % (len(leak), ', '.join('%s %d' % (t, sum(r['koi'] in leak and r['run'] == run for r in rows)) for run, t in RUNS)))
for x in (0.15, 0.2, 0.3, 0.4, 0.5):
    a = mean_z(lambda r: True, x); b = mean_z(lambda r: r['koi'] not in leak, x); c = mean_z(lambda r: True, x, 'z_chance')
    print('  x=%.2f  all: %+.3f +- %.3f (%d)   without the %d leaking: %+.3f +- %.3f   control: %+.3f +- %.3f' % (x, a[0], a[1], a[2], len(leak), b[0], b[1], c[0], c[1]))
print('  the subset the advocate named: confirmed, P > 100 d, insolation 0.2 to 5')
sub = lambda r: r['run'] == 'out' and r['conf'] and temp(r)
for x in (0.15, 0.2, 0.3, 0.4, 0.5):
    a = mean_z(sub, x); c = mean_z(sub, x, 'z_chance')
    print('  x=%.2f  transits %+.3f +- %.3f (%d planets, %d positive)   control %+.3f +- %.3f (%d positive)   difference %+.2f +- %.2f' % (
        x, a[0], a[1], a[2], a[3], c[0], c[1], c[3], a[0] - c[0], np.hypot(a[1], c[1])))
print('  the same subset, heights instead of z at x=0.15 (ppm): median %.0f; the six highest z: %s' % (
    np.median([r['per_f'][0.15]['bump_ppm'] for r in rows if sub(r) and r['per_f'][0.15].get('bump_ppm') is not None]),
    ', '.join('%s %.1f' % (r['koi'], r['per_f'][0.15]['z']) for r in sorted([r for r in rows if sub(r) and r['per_f'][0.15].get('z') is not None], key=lambda r: -r['per_f'][0.15]['z'])[:6])))
print('  how unusual is a difference this large among subsets of this kind? 3 samples x confirmed/all x 3 insolation classes x 5 distances:')
diffs = []
for run, t in RUNS:
    for cn, cf in (('confirmed', lambda r: r['conf']), ('all', lambda r: True)):
        for iname, isel in (('0.2-5', temp), ('above 5', lambda r: r['insol'] > 5), ('any', lambda r: True)):
            for x in (0.15, 0.2, 0.3, 0.4, 0.5):
                s = lambda r, run=run, cf=cf, isel=isel: r['run'] == run and cf(r) and isel(r)
                a = mean_z(s, x); c = mean_z(s, x, 'z_chance')
                if a[2] >= 30:
                    diffs.append(((a[0] - c[0]) / np.hypot(a[1], c[1]), t, cn, iname, x, a[2]))
diffs.sort(reverse=True)
print('  %d subsets with 30 planets or more; the difference in units of its error: highest %s; lowest %s' % (
    len(diffs), '; '.join('%+.1f (%s, %s, %s, x=%.2f, %d)' % d for d in diffs[:3]), '; '.join('%+.1f (%s, %s, %s, x=%.2f, %d)' % d for d in diffs[-3:])))
print('  beyond +2: %d, beyond -2: %d, of %d (independent looks would give about %.1f each)' % (sum(d[0] > 2 for d in diffs), sum(d[0] < -2 for d in diffs), len(diffs), 0.0228 * len(diffs)))
