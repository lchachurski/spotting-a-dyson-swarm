#!/usr/bin/env python3
"""fake_wafer.py: is an edge with the gradual shape of a silicon sheet found by the sharp-cliff search, with every rule applied?
(test 09 of idea 3; the count that test 08, section 5.7, left open)

    cd cutoff && ../flarestack/.venv/bin/python -B extra/advocate/fake_wafer.py [stars per patch, default 500] [thickness in um, default 200]

In real judged stars (hot group left out) the light is dimmed by depth x shape(wavelength), where the shape is the absorption of a
silicon sheet of the given thickness, 1 where the sheet is opaque (step.silicon, Green's table). The faked star then goes through what
a real star goes through in search7: the scatter rule with rule 9, the rule against changes between visits, the rule against brief
changes, the score against its colour group at every trial cutoff of the two zones below the gap (median of three neighbours,
highest of the zone), the two checks of search6 for scores of 4 or more, and the bars. Found = above a bar in one of the two zones.

Reads single stars from rows.npy by memory map. Writes nothing.
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import patch as P
import search2, search3, search4, search6, search7
from fake_cliffs7 import changed

N = ('kepler', 'north', 'mid', 'cap2', 'cap3', 'cap4', 'cap5')
STARS = int(sys.argv[1]) if len(sys.argv) > 1 else 500
THICK = float(sys.argv[2]) if len(sys.argv) > 2 else 200.0
DEPTHS = (0.10, 0.15, 0.20, 0.30, 0.40, 0.50)
GRID = search3.GRID
ZON = [[j for j, c in enumerate(GRID) if lo - 1e-9 <= c < up - 1e-9] for lo, up in ((0.82, 0.92), (0.92, 1.04))]


def span(rows, star):
    c = rows['star']; lo, hi = 0, len(c)
    while lo < hi:
        m = (lo + hi) // 2
        if int(c[m]) < star: lo = m + 1
        else: hi = m
    a = lo; hi = len(c)
    while lo < hi:
        m = (lo + hi) // 2
        if int(c[m]) <= star: lo = m + 1
        else: hi = m
    return a, lo


keys = ('found', 'over', 'void7', 'void8', 'noisy_out', 'changed', 'aside', 'top', 'cut', 'depth')
ALL = {}
for n in N:
    search2.init(n)
    G = search2._G; step, vis = G['step'], G['visits']
    g = np.load(os.path.join(P.out_dir(n), 'search6_groups.npz')); fk = np.load(os.path.join(P.out_dir(n), 'fake_cliffs7.npz'))
    bar = fk['bar'][:2]; let_in = fk['bar_let_in'][:2]            # the two zones below the gap (cutoffs 0.90 and 0.98 of the saved fakes)
    ok = np.where(g['judged_group'] < search3.GROUPS)[0]
    pick = np.random.default_rng(7).choice(ok, min(STARS, len(ok)), replace=False)
    R = {k: np.zeros((len(pick), len(DEPTHS))) for k in keys}
    for ip, o in enumerate(pick):
        a, b = span(G['rows'], int(g['judged_star'][o])); grp = int(g['judged_group'][o])
        r = np.array(G['rows'][a:b]); det, mjd = G['img']['det'][r['img']], G['img']['mjd'][r['img']]
        k, _ = search2.clean(r, det)
        w, f, f3, d, t = r['wave'][k].astype(float), r['f5'][k].astype(float), r['f3'][k].astype(float), det[k].astype(float), mjd[k].astype(float)
        mid, inn = g['mid'][grp], g['inner'][grp]
        shape = step.silicon(w, THICK) / step.silicon(0.76, THICK)
        for idp, dp in enumerate(DEPTHS):
            fac = 1 - dp * shape; fi = f * fac
            try:
                o0 = step.fit(w, fi, d)
            except Exception:
                continue
            s0 = 100 * o0['rms']
            chg = changed(vis, fi / o0['base'] / (1 + o0['join'] * (d == 2)) - 1, t, d, o0['keep'])
            ev = search4.brief(w, d, t, fi / (o0['base'] + o0['med'] * o0['join'] * (d == 2)) - 1)
            aside = bool(ev[3]) or bool(ev[4])
            z = np.full(len(GRID), np.nan); cl = np.full(len(GRID), np.nan); low = s0
            for j in ZON[0] + ZON[1]:
                cc = GRID[j]
                if ((w >= cc - search3.LOCAL) & (w < cc)).sum() < search3.NEED or ((w >= cc) & (w < cc + search3.LOCAL)).sum() < search3.NEED or not np.isfinite(mid[j]):
                    continue
                try:
                    q = step.fit(w, fi, d, cc)
                except Exception:
                    continue
                if np.isfinite(q['cliff']) and q['cliff_err'] > 0:
                    z[j] = (100 * q['cliff'] - mid[j]) / np.hypot(100 * q['cliff_err'], inn[j]); cl[j] = 100 * q['cliff']; low = min(low, 100 * q['rms'])
            zs = np.full(len(GRID), np.nan)
            for j in range(1, len(GRID) - 1):
                tr = z[j - 1:j + 2]
                if np.isfinite(tr).all():
                    zs[j] = np.median(tr)
            steady = s0 <= search7.LIMIT; back = (not steady) and low <= search7.LIMIT
            best = (False, -np.inf, np.nan, np.nan, False, False, False)
            for zi, js in enumerate(ZON):
                v = zs[js]
                if not np.isfinite(v).any():
                    continue
                j = js[int(np.nanargmax(v))]; top = float(zs[j]); why = ''
                if top >= search6.MINS:
                    try:
                        why, _ = search6.checks(step, w, fi, f3 * fac, d, float(GRID[j]), float(cl[j]))
                    except Exception:
                        why = 'x'
                over = top >= (bar[zi] if steady else let_in[zi])
                good = over and not why and not chg and not aside and (steady or back)
                cand = (good, top, GRID[j], cl[j], over, 'next to the cutoff' in why or 'too few' in why, 'core' in why)
                if (cand[0], cand[1]) > (best[0], best[1]):
                    best = cand
            R['found'][ip, idp], R['top'][ip, idp], R['cut'][ip, idp], R['depth'][ip, idp], R['over'][ip, idp], R['void7'][ip, idp], R['void8'][ip, idp] = best
            R['noisy_out'][ip, idp] = (not steady) and not back; R['changed'][ip, idp] = chg; R['aside'][ip, idp] = aside
    ALL[n] = R
    print('   %-7s done, %d stars' % (n, len(pick)), flush=True)

print('\nAN EDGE SHAPED LIKE A SILICON SHEET %.0f um THICK, every rule applied; percent of stars' % THICK)
print('   the sheet absorbs %.0f%% at 0.90 um, %.0f%% at 0.95, %.0f%% at 1.00, %.0f%% at 1.05, %.0f%% at 1.10 (of what it absorbs at 0.76 um)'
      % tuple(100 * search2._G['step'].silicon(x, THICK) / search2._G['step'].silicon(0.76, THICK) for x in (0.90, 0.95, 1.00, 1.05, 1.10)))
print('   light hidden where the sheet is opaque:      ' + '  '.join('%4.0f%%' % (100 * dp) for dp in DEPTHS))
six = {k: np.concatenate([ALL[n][k] for n in N[1:]]) for k in keys}
sh = np.array([100 * ALL[n]['found'].mean(axis=0) for n in N[1:]])
print('   found, six patches (lowest patch):          ' + '  '.join('%4.0f ' % v for v in sh.min(axis=0)))
print('   found, six patches (highest patch):         ' + '  '.join('%4.0f ' % v for v in sh.max(axis=0)))
print('   found, Kepler field:                        ' + '  '.join('%4.0f ' % v for v in 100 * ALL['kepler']['found'].mean(axis=0)))
for k, lab in (('over', 'score above the bar, before the other rules'), ('void7', 'void: images next to the cutoff (rule 7)  '), ('void8', 'void: the core (rule 8)                   '),
               ('noisy_out', 'scatter above 4% even with a cliff        '), ('changed', 'set aside: changed between visits         '), ('aside', 'set aside: brief change                   ')):
    print('   six patches, %s: ' % lab + '  '.join('%4.0f ' % v for v in 100 * six[k].mean(axis=0)))
print('   six patches, median score of the best zone:  ' + '  '.join('%5.1f' % v for v in np.nanmedian(np.where(np.isfinite(six['top']), six['top'], np.nan), axis=0)))
print('   six patches, median cutoff the fit chooses:  ' + '  '.join('%5.2f' % v for v in np.nanmedian(six['cut'], axis=0)))
print('   six patches, median depth the fit gives (%): ' + '  '.join('%5.1f' % v for v in np.nanmedian(six['depth'], axis=0)))
