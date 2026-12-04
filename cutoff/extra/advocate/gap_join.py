#!/usr/bin/env python3
"""gap_join.py: a first search inside the gap from 1.04 to 1.15 um, from numbers the search already stored (test 09 of idea 3).

    cd cutoff && ../flarestack/.venv/bin/python -B extra/advocate/gap_join.py [stars per patch, default 1000]

The fit of every star has a free offset between the two detectors (the "join"), which meet at 1.10 to 1.13 um. A cliff with
its cutoff inside the gap dims detector 1 against detector 2, so it sits in that number. search3.npz holds every star's join.

1. The join of every judged star against the stars of its colour group in its patch: excess = join - middle of the group;
   score = excess / sqrt(own uncertainty^2 + spread of the group^2). The highest scores are listed.
2. Fake cliffs with cutoffs from 1.05 to 1.14 um in real judged stars, through the rules that decide whether a star is judged
   (scatter up to 4% around the curve without a cliff; no change between visits; no brief change), then the same score.
   The bar is taken as in the paper: half a point above the highest score of the Kepler field.

Not done here, so this is a first search and not the standing one: no check in the star's core, no check visit by visit,
no rule for the stars' own bands at the join. Reads single stars from rows.npy by memory map. Writes nothing.
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import patch as P
import search2, search3, search4, search7
from fake_cliffs7 import changed

N = ('kepler', 'north', 'mid', 'cap2', 'cap3', 'cap4', 'cap5')
STARS = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
CUTS = (1.05, 1.07, 1.09, 1.11, 1.13, 1.14)
DEPTHS = (0.05, 0.08, 0.10, 0.15, 0.20, 0.30)
rob = lambda v: 1.4826 * np.median(abs(v - np.median(v)))


def table(name):
    """Join, its uncertainty and colour group of every judged star of a patch; the middle and spread of each group."""
    out = P.out_dir(name)
    z = np.load(os.path.join(out, 'search3.npz')); g = np.load(os.path.join(out, 'search6_groups.npz'))
    row = {int(s): i for i, s in enumerate(z['star'])}
    idx = np.array([row[int(s)] for s in g['judged_star']])
    grp = g['judged_group']
    join, err = z['join'][idx], z['join_err'][idx]
    mid = np.full(grp.max() + 1, np.nan); spr = np.full(grp.max() + 1, np.nan)
    for q in range(grp.max() + 1):
        k = grp == q
        if k.sum() >= 20:
            mid[q], spr[q] = np.median(join[k]), rob(join[k])
    exc = join - mid[grp]
    return dict(star=g['judged_star'], sid=z['source_id'][idx], grp=grp, join=join, err=err, exc=exc, score=exc / np.hypot(err, spr[grp]), mid=mid, spr=spr,
                col=(z['bp'] - z['rp'])[idx], mjy=z['mjy'][idx])


T = {n: table(n) for n in N}
print('1. THE JOIN OF THE JUDGED STARS (percent; detector 2 against detector 1)')
for n in N:
    t = T[n]
    print('   %-7s %6d stars; middle of the groups %.1f to %.1f; spread within a group %.1f to %.1f; own uncertainty, median %.1f; excess: 99.9%% below %+.1f, highest %+.1f; score: highest %.1f, then %s'
          % (n, len(t['join']), np.nanmin(t['mid'][:20]), np.nanmax(t['mid'][:20]), np.nanmin(t['spr'][:20]), np.nanmax(t['spr'][:20]), np.median(t['err']), np.percentile(t['exc'], 99.9), t['exc'].max(),
             t['score'].max(), ' '.join('%.1f' % v for v in np.sort(t['score'])[::-1][1:5])))
six = {k: np.concatenate([T[n][k] for n in N[1:]]) for k in ('exc', 'score', 'sid', 'col', 'mjy', 'join', 'err', 'grp')}
six['patch'] = np.concatenate([[n] * len(T[n]['exc']) for n in N[1:]])
print('   six patches away from the Milky Way, %d stars: excess of +6%% or more: %d; +8%%: %d; +10%%: %d; +12%%: %d. Kepler field, %d stars: %d, %d, %d, %d'
      % (len(six['exc']), (six['exc'] >= 6).sum(), (six['exc'] >= 8).sum(), (six['exc'] >= 10).sum(), (six['exc'] >= 12).sum(), len(T['kepler']['exc']),
         (T['kepler']['exc'] >= 6).sum(), (T['kepler']['exc'] >= 8).sum(), (T['kepler']['exc'] >= 10).sum(), (T['kepler']['exc'] >= 12).sum()))
print('   the other side (join below the group, which no swarm gives): six patches -6%%: %d, -8%%: %d, -10%%: %d; Kepler field: %d, %d, %d'
      % ((six['exc'] <= -6).sum(), (six['exc'] <= -8).sum(), (six['exc'] <= -10).sum(), (T['kepler']['exc'] <= -6).sum(), (T['kepler']['exc'] <= -8).sum(), (T['kepler']['exc'] <= -10).sum()))
BAR = float(T['kepler']['score'].max()) + 0.5
print('   bar, as in the paper (highest score of the Kepler field plus half a point): %.1f; stars of the six patches at or above it: %d' % (BAR, (six['score'] >= BAR).sum()))
print('   the ten highest scores of the six patches:')
for o in np.argsort(-six['score'])[:10]:
    print('      %-6s Gaia DR3 %d  score %.1f  join %+.1f +- %.1f%%, %+.1f above its group; colour %.2f (group %d), %.1f mJy'
          % (six['patch'][o], six['sid'][o], six['score'][o], six['join'][o], six['err'][o], six['exc'][o], six['col'][o], six['grp'][o] + 1, six['mjy'][o]))
t = T['kepler']
print('   the five highest of the Kepler field:')
for o in np.argsort(-t['score'])[:5]:
    print('      kepler Gaia DR3 %d  score %.1f  join %+.1f +- %.1f%%, %+.1f above its group; colour %.2f (group %d), %.1f mJy' % (t['sid'][o], t['score'][o], t['join'][o], t['err'][o], t['exc'][o], t['col'][o], t['grp'][o] + 1, t['mjy'][o]))


# ------------------------------------------------------------------ fake cliffs inside the gap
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


print('\n2. FAKE CLIFFS INSIDE THE GAP, %d judged stars per patch; found = judged by the three rules and join score at or above %.1f' % (STARS, BAR))
res = {}
for n in N:
    search2.init(n)
    G = search2._G; step, vis = G['step'], G['visits']
    t = T[n]
    pick = np.random.default_rng(7).choice(len(t['star']), min(STARS, len(t['star'])), replace=False)
    found = np.zeros((len(pick), len(DEPTHS), len(CUTS)), bool); out3 = np.zeros((len(pick), len(DEPTHS), len(CUTS), 3), bool)
    rise = np.full((len(pick), len(DEPTHS), len(CUTS)), np.nan); between = np.zeros((len(pick), len(CUTS)))
    same = []
    for ip, o in enumerate(pick):
        a, b = span(G['rows'], int(t['star'][o]))
        r = np.array(G['rows'][a:b]); det, mjd = G['img']['det'][r['img']], G['img']['mjd'][r['img']]
        k, _ = search2.clean(r, det)
        w, f, d, tt = r['wave'][k].astype(float), r['f5'][k].astype(float), det[k].astype(float), mjd[k].astype(float)
        o0 = step.fit(w, f, d)
        same.append(100 * o0['join'] - t['join'][o])
        q = int(t['grp'][o])
        for ic, c in enumerate(CUTS):
            between[ip, ic] = ((d == 1) & (w >= c)).sum()
            for idp, dp in enumerate(DEPTHS):
                fi = f * np.where(w < c, 1 - dp, 1.0)
                try:
                    s = step.fit(w, fi, d)
                    noisy = 100 * s['rms'] > search7.LIMIT
                    chg = changed(vis, fi / s['base'] / (1 + s['join'] * (d == 2)) - 1, tt, d, s['keep'])
                    ev = search4.brief(w, d, tt, fi / (s['base'] + s['med'] * s['join'] * (d == 2)) - 1)
                    aside = bool(ev[3]) or bool(ev[4])
                except Exception:
                    continue
                exc = 100 * s['join'] - t['mid'][q]
                sc = exc / np.hypot(100 * s['join_err'], t['spr'][q])
                rise[ip, idp, ic] = 100 * s['join'] - 100 * o0['join']
                out3[ip, idp, ic] = (noisy, chg, aside)
                found[ip, idp, ic] = (sc >= BAR) and not noisy and not chg and not aside
    res[n] = (found, rise, out3, between)
    print('   %-7s check: the join fitted here differs from the stored one by %.2f%% at most (median %.3f)' % (n, np.max(abs(np.array(same))), np.median(abs(np.array(same)))))
print('   share found, percent: six patches (lowest to highest patch) | Kepler field')
print('   hidden   ' + '   '.join('%.2f um      ' % c for c in CUTS))
for idp, dp in enumerate(DEPTHS):
    sh = np.array([100 * res[n][0][:, idp, :].mean(axis=0) for n in N[1:]]); kf = 100 * res['kepler'][0][:, idp, :].mean(axis=0)
    print('   %3.0f%%     ' % (100 * dp) + '   '.join('%3.0f-%-3.0f | %3.0f' % (sh[:, ic].min(), sh[:, ic].max(), kf[ic]) for ic in range(len(CUTS))))
print('   rise of the join for a cliff hiding 15%, median over the stars of the six patches: ' + '  '.join('%.2f um %+.1f%%' % (c, np.nanmedian(np.concatenate([res[n][1][:, DEPTHS.index(0.15), ic] for n in N[1:]]))) for ic, c in enumerate(CUTS)))
print('   images of detector 1 redward of the cutoff, median: ' + '  '.join('%.2f um %.0f' % (c, np.median(np.concatenate([res[n][3][:, ic] for n in N[1:]]))) for ic, c in enumerate(CUTS)))
i15 = DEPTHS.index(0.15); i30 = DEPTHS.index(0.30)
for lab, idp in (('15%', i15), ('30%', i30)):
    o3 = np.concatenate([res[n][2][:, idp] for n in N[1:]])
    print('   six patches, %s hidden: thrown out by the scatter rule %s | set aside as changed between visits %s | set aside for a brief change %s (percent, by cutoff)'
          % (lab, ' '.join('%.0f' % (100 * o3[:, ic, 0].mean()) for ic in range(len(CUTS))), ' '.join('%.0f' % (100 * o3[:, ic, 1].mean()) for ic in range(len(CUTS))), ' '.join('%.0f' % (100 * o3[:, ic, 2].mean()) for ic in range(len(CUTS)))))
