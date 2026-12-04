#!/usr/bin/env python3
"""fake_band.py: a collector that reflects (or lets pass) only a BAND of the light it cannot use, and absorbs the rest: is the bright
band it leaves in the star's spectrum found by the sharp-cliff search, with every rule applied? (test 09 of idea 3, round 2, point 2.2)

    cd cutoff && ../flarestack/.venv/bin/python -B extra/advocate/fake_band.py [stars per patch, default 200]

In real judged stars (hot group left out) the light is dimmed by the depth everywhere except between the cutoff (0.90 um) and the red
end of the band. A red end of 9.99 is the plain cliff (control). Where real covers end their reflection is not known to us: the red
ends are free numbers. The faked star goes through what a real star goes through in search7, exactly as in fake_wafer.py (this file
is that one with another shape): the scatter rule with rule 9, the rule against changes between visits, the rule against brief
changes, the score at every trial cutoff of the two zones below the gap, the two checks of search6, and the bars.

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
STARS = int(sys.argv[1]) if len(sys.argv) > 1 else 200
CUT = 0.90
ENDS = (9.99, 1.40, 1.25, 1.00)
TAUS = (0.15, 0.20, 0.30)
DEPTHS = [(e, t) for e in ENDS for t in TAUS]                   # every pair of red end and depth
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
        for idp, (end, dp) in enumerate(DEPTHS):
            shape = np.where((w >= CUT) & (w < end), 0.0, 1.0)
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

print('\nA BRIGHT BAND FROM %.2f um TO A RED END (dimmed by the depth everywhere else), every rule applied; percent of stars; %d stars per patch' % (CUT, STARS))
six = {k: np.concatenate([ALL[n][k] for n in N[1:]]) for k in keys}
sh = np.array([100 * ALL[n]['found'].mean(axis=0) for n in N[1:]])
kp = 100 * ALL['kepler']['found'].mean(axis=0)
for ie, end in enumerate(ENDS):
    cols = [ie * len(TAUS) + it for it in range(len(TAUS))]
    print('   red end of the band: %s' % ('none, a plain cliff (control)' if end > 2 else '%.2f um' % end))
    print('      light hidden:                                 ' + '  '.join('%4.0f%%' % (100 * t) for t in TAUS))
    print('      found, six patches (lowest to highest patch): ' + '  '.join('%2.0f-%-3.0f' % (sh[:, c].min(), sh[:, c].max()) for c in cols))
    print('      found, Kepler field:                          ' + '  '.join('%4.0f ' % kp[c] for c in cols))
    for k, lab in (('over', 'score above the bar, before the other rules  '), ('void7', 'void: images next to the cutoff (rule 7)     '), ('void8', 'void: the core (rule 8)                      '),
                   ('noisy_out', 'scatter above 4% even with a cliff           '), ('changed', 'set aside: changed between visits            '), ('aside', 'set aside: brief change                      ')):
        print('      six patches, %s: ' % lab + '  '.join('%4.0f ' % (100 * six[k][:, c].mean()) for c in cols))
    print('      six patches, median depth the fit gives (%):  ' + '  '.join('%5.1f' % np.nanmedian(six['depth'][:, c]) for c in cols))
