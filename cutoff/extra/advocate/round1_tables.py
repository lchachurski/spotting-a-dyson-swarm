#!/usr/bin/env python3
"""round1_tables.py: the advocate's numbers of round 1, counted again from saved tables only (test 09 of idea 3).

    cd cutoff && ../flarestack/.venv/bin/python -B extra/advocate/round1_tables.py

Reads: out_patch_*/search4_brief.csv, data_catalogs/vari_*.csv, changers3.txt, out_patch_*/fake_cliffs7.npz,
out_patch_*/fake_cliffs7_deep.npz, out_patch_*/search6_groups.npz. Writes nothing. Seconds.
"""
import csv, os, sys
from math import comb
import numpy as np

C = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
N = ('kepler', 'north', 'mid', 'cap2', 'cap3', 'cap4', 'cap5')
SIX = N[1:]
LIMIT = 4.0          # the scatter limit of the search, percent (search7.LIMIT)


def out(name, f):
    return os.path.join(C, 'out_patch_%s' % name, f)


# ------------------------------------------------------------------ point 1.2: the stars set aside for a brief change
print('POINT 1.2. Stars set aside for a brief change (search4_brief.csv), against Gaia\'s record of variable stars')
tot = 0; both = 0; low = []; det = {1: 0, 2: 0, 'both sides of the join': 0}; high_only = 0; cls = {}
per_patch = {}
for n in N:
    vari = {int(r['source_id']): r for r in csv.DictReader(open(os.path.join(C, 'data_catalogs', 'vari_%s.csv' % n)))}
    k = 0
    for r in csv.DictReader(open(out(n, 'search4_brief.csv'))):
        tot += 1
        if r['also_changed_between_visits'] == '1':
            both += 1
            continue
        k += 1
        v = vari.get(int(r['source_id']))
        c = 'not in Gaia\'s table of variable stars' if v is None else (v['best_class_name'] or 'in the table, no class')
        cls[c] = cls.get(c, 0) + 1
        if r['low_runs'] not in ('', '0'):
            low.append(-float(r['low_middle_pct']))
            a, b = float(r['low_um_from']), float(r['low_um_to'])
            det[1 if b < 1.105 else 2 if a > 1.095 else 'both sides of the join'] += 1
        else:
            high_only += 1
    per_patch[n] = k
print('   rows in all: %d; also changed between visits (counted under that rule): %d; left: %d  %s' % (tot, both, tot - both, per_patch))
print('   with a run of LOW exposures: %d (a run of high ones only: %d); depth of the strongest low run: median %.1f%%, quartiles %.1f%% and %.1f%%, deepest %.1f%%'
      % (len(low), high_only, np.median(low), np.percentile(low, 25), np.percentile(low, 75), max(low)))
print('   the strongest low run lies in detector 1 (below 1.10 um): %d; in detector 2: %d; across the join: %d' % (det[1], det[2], det['both sides of the join']))
n1, n2 = det[1], det[2]
p = sum(comb(n1 + n2, i) for i in range(max(n1, n2), n1 + n2 + 1)) / 2 ** (n1 + n2) * 2
print('   if dips fell on the two detectors alike: a split at least this uneven in %.1f%% of cases (two-sided binomial test, the standard test for a share)' % (100 * min(1, p)))
for c, k in sorted(cls.items(), key=lambda x: -x[1]):
    print('   %-45s %4d' % (c, k))

# ------------------------------------------------------------------ point 1.4: could the rule "confined" be met?
print('\nPOINT 1.4. Test 06: the rule "confined to the short wavelengths" is |c4| + 2 s4 <= |c1|/4')
sec = None; rows = {1: [], 2: []}; nodata = {1: 0, 2: 0}
for ln in open(os.path.join(C, 'changers3.txt')):
    if ln.startswith('====='):
        sec = 1 if 'detector 1 alone' in ln else 2
        continue
    p_ = ln.split('|')
    if sec is None or len(p_) < 6 or not p_[0].split() or p_[0].split()[0] not in N:
        continue
    c1, e1 = (float(x) for x in p_[1].split()[:2])
    t = p_[2].split()
    try:
        c4, s4 = float(t[0]), float(t[1])
    except (ValueError, IndexError):
        nodata[sec] += 1
        continue
    rows[sec].append((c1, e1, c4, s4, p_[-1].strip()))
for sec in (1, 2):
    r = rows[sec]
    could = [x for x in r if 2 * x[3] <= abs(x[0]) / 4]
    ver = {}
    for x in r:
        ver[x[4]] = ver.get(x[4], 0) + 1
    same = sum(1 for x in r if x[0] * x[2] > 0)
    ratio = np.median([x[2] / x[0] for x in r])
    print('   changed in detector %d alone: %d stars with partner images (%d without)' % (sec, len(r), nodata[sec]))
    print('      verdicts: %s' % ver)
    print('      the partner changed in the same direction in %d of %d; median c4/c1 %.2f; median s4 %.1f%%; median |c1| %.1f%%' % (same, len(r), ratio, np.median([x[3] for x in r]), np.median([abs(x[0]) for x in r])))
    print('      stars in which the rule could be met at all, that is 2 s4 <= |c1|/4: %d of %d; their verdicts: %s' % (len(could), len(r), [x[4] for x in could]))
    if sec == 1:
        n_ = len(r); pb = sum(comb(n_, i) for i in range(same, n_ + 1)) / 2 ** n_
        print('      if nothing had changed in the partner, its sign would be a coin toss: %d or more of %d alike has probability %.1e (binomial)' % (same, n_, pb))
        # how many are compatible with no change at all in the partner, and how many with the same share as in detector 1
        zero = sum(1 for x in r if abs(x[2]) <= 2 * x[3]); full = sum(1 for x in r if abs(x[2] - x[0]) <= 2 * np.hypot(x[3], x[1]))
        print('      within two uncertainties of no change in the partner: %d of %d; within two of the same change as in detector 1: %d of %d' % (zero, n_, full, n_))


# ------------------------------------------------------------------ points 1.3 and 1.6: the saved fake cliffs under other bars and by colour group
def found(p, bar=None, let_in=None):
    """The count of fake_cliffs7.counts(), rule 9, from the saved arrays. Arrays are star x depth x cutoff."""
    bar = p['bar'] if bar is None else bar; let_in = p['bar_let_in'] if let_in is None else let_in
    ok = ~p['aside'] & ~p['void'] & ~p['changed']
    steady = p['scatter0'] <= LIMIT
    return ((p['score'] >= bar[None, None, :]) & ok & steady) | ((p['score'] >= let_in[None, None, :]) & ok & ~steady & (p['scatter_best'] <= LIMIT))


packs = {n: dict(np.load(out(n, 'fake_cliffs7.npz'))) for n in N}
cuts = packs['kepler']['cuts']; depths = packs['kepler']['depths']
print('\nPOINTS 1.3 and 1.6. The saved fake cliffs (fake_cliffs7.npz): cutoffs %s, depths %s' % (list(cuts), list(depths)))
print('   bars by cutoff as saved: %s; for stars let in by rule 9: %s' % (list(packs['kepler']['bar']), list(packs['kepler']['bar_let_in'])))


def ranges(fn, names=SIX):
    """For each depth and cutoff, the lowest and highest share over the patches named (percent)."""
    sh = np.array([100 * fn(n).mean(axis=0) for n in names])       # patch x depth x cutoff
    return sh.min(axis=0), sh.max(axis=0)


def show(lo, hi, label):
    print('   ' + label)
    for i, dp in enumerate(depths):
        print('      %3.0f%% hidden: ' % (100 * dp) + '   '.join('%.2f um %3.0f-%-3.0f' % (c, lo[i, j], hi[i, j]) for j, c in enumerate(cuts)))


lo, hi = ranges(lambda n: found(packs[n]))
show(lo, hi, 'as in the paper (six patches, lowest and highest patch):')
i45 = int(np.argmin(abs(cuts - 1.45)))
for newbar in (6.35, 6.0):
    def f(n, nb=newbar):
        b = packs[n]['bar'].copy(); l = packs[n]['bar_let_in'].copy(); b[i45] = nb; l[i45] = max(nb, l[i45] - (6.9 - nb))
        return found(packs[n], b, l)
    lo, hi = ranges(f)
    print('   with the bar of the fourth zone at %.2f instead of 6.9 (%s; bar of the stars let in lowered by the same amount), at 1.45 um:' % (newbar, 'the next star of the Kepler field, 5.85, plus half a point' if newbar > 6.2 else 'the highest score of the six other patches, 5.5, plus half a point'))
    for i, dp in enumerate(depths):
        print('      %3.0f%% hidden: six patches %3.0f-%-3.0f   Kepler field %3.0f' % (100 * dp, lo[i, i45], hi[i, i45], 100 * f('kepler').mean(axis=0)[i, i45]))

# by colour group
print('\n   POINT 1.6. The same fakes by colour group (20 groups of equal size by Gaia colour, group 20 the reddest; the hot stars are a 21st group)')
grp = {}
for n in N:
    g = np.load(out(n, 'search6_groups.npz'))
    lut = dict(zip(g['judged_star'].tolist(), g['judged_group'].tolist()))
    grp[n] = np.array([lut[int(s)] for s in packs[n]['star']])
    if n == 'kepler' or n == 'mid':
        e = g['edges']
        print('   %s: the reddest group runs from colour %.2f to %.2f; the group before it from %.2f' % (n, e[-2], e[-1], e[-3]))
i15 = int(np.argmin(abs(depths - 0.15))); i10 = int(np.argmin(abs(depths - 0.10))); i20 = int(np.argmin(abs(depths - 0.20)))
print('   share found, percent, six patches pooled; columns are the cutoffs %s' % list(cuts))
allf = np.concatenate([found(packs[n]) for n in SIX]); allg = np.concatenate([grp[n] for n in SIX])
for gi in list(range(20)) + [20]:
    k = allg == gi
    if k.sum() == 0:
        continue
    print('      group %2d (%4d stars): 10%% hidden: %s | 15%%: %s | 20%%: %s' % (gi + 1, k.sum(), ' '.join('%3.0f' % (100 * allf[k][:, i10, j].mean()) for j in range(len(cuts))),
          ' '.join('%3.0f' % (100 * allf[k][:, i15, j].mean()) for j in range(len(cuts))), ' '.join('%3.0f' % (100 * allf[k][:, i20, j].mean()) for j in range(len(cuts)))))
print('   the reddest group, patch by patch (stars; share found at 15%% hidden by cutoff; at 10%% by cutoff)')
for n in N:
    k = grp[n] == 19; f = found(packs[n])[k]
    print('      %-7s %4d   15%%: %s   10%%: %s   20%%: %s' % (n, k.sum(), ' '.join('%3.0f' % (100 * f[:, i15, j].mean()) for j in range(len(cuts))), ' '.join('%3.0f' % (100 * f[:, i10, j].mean()) for j in range(len(cuts))),
          ' '.join('%3.0f' % (100 * f[:, i20, j].mean()) for j in range(len(cuts)))))
k = allg < 19
print('   all groups but the reddest and the hot, six patches pooled: 15%% hidden: %s; 10%%: %s' % (' '.join('%3.0f' % (100 * allf[k][:, i15, j].mean()) for j in range(len(cuts))), ' '.join('%3.0f' % (100 * allf[k][:, i10, j].mean()) for j in range(len(cuts)))))
# why the reddest group loses them: which rule
print('   the reddest group, six patches pooled, 15%% hidden: what keeps a fake from being found (percent of fakes; a fake can fall under several)')
k = allg == 19
P6 = {key: np.concatenate([packs[n][key] for n in SIX]) for key in ('score', 'aside', 'void', 'changed', 'scatter0', 'scatter_best')}
bar = packs['mid']['bar']
for j, c in enumerate(cuts):
    s = P6['score'][k][:, i15, j]
    print('      %.2f um: score below the bar %3.0f (no score at all %3.0f) | set aside for a brief change %3.0f | void by the two checks %3.0f | changed between visits %3.0f | scatter above 4%% even with a cliff %3.0f | median score %.1f against a bar of %.1f'
          % (c, 100 * np.mean(~(s >= bar[j])), 100 * np.mean(~np.isfinite(s)), 100 * P6['aside'][k][:, i15, j].mean(), 100 * P6['void'][k][:, i15, j].mean(), 100 * P6['changed'][k][:, i15, j].mean(),
             100 * np.mean((P6['scatter0'][k][:, i15, j] > LIMIT) & ~(P6['scatter_best'][k][:, i15, j] <= LIMIT)), np.nanmedian(s), bar[j]))

# ------------------------------------------------------------------ what the counts mean as limits, by class of star
print('\n   POINT 1.6. Limits by class: stars in which a sharp cliff hiding 15% would have been found, and the 95% limit 3.0/N (no star with one)')
nj = {n: len(np.load(out(n, 'search6_groups.npz'))['judged_star']) for n in N}
ng = {n: np.bincount(np.load(out(n, 'search6_groups.npz'))['judged_group'], minlength=21) for n in N}
for label, sel in (('all judged stars', lambda gg: gg >= 0), ('all but the reddest twentieth and the hot stars', lambda gg: gg < 19), ('the reddest twentieth', lambda gg: gg == 19), ('the hot stars', lambda gg: gg == 20)):
    for which, js in (('lowest of the cutoffs 0.90 to 1.30 um', [0, 1, 2, 3]),):
        tot = 0.0; stars = 0
        for n in N:
            k = sel(grp[n]); f = found(packs[n])[k][:, i15, :]
            share = min(f[:, j].mean() for j in js)
            cnt = int(sel(np.arange(21)[:, None] * 0 + np.arange(21)[:, None]).ravel()[:21].dot(ng[n])) if False else int(ng[n][[q for q in range(21) if sel(np.array([q]))[0]]].sum())
            tot += share * cnt; stars += cnt
        print('      %-48s %7d stars of the main selection; found in %7.0f (%s, patch by patch); fewer than one star in %.0f has such a cliff' % (label, stars, tot, which, tot / 3.0))
