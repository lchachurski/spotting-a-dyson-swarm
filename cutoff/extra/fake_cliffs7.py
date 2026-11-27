#!/usr/bin/env python3
"""fake_cliffs7.py: what would the search have found, with every rule of the search applied to the faked star?

    python extra/fake_cliffs7.py kepler                                   # 3,000 judged stars of one patch, at random
    python extra/fake_cliffs7.py hot kepler north mid cap2 cap3 cap4 cap5  # judged hot stars of the patches named, pooled (at most 1,500 a patch)
    FAKE_DEPTHS=0.3,0.4,0.5 FAKE_STARS=1000 FAKE_TAG=_deep python extra/fake_cliffs7.py kepler      # deeper cliffs, fewer stars

Needs `search6.py judge` and `search7.py judge`. The same stars, cutoffs and depths as fake_cliffs6.py.

What fake_cliffs3.py to fake_cliffs6.py left out. A faked star was scored, put through the rule against brief
changes and through the two checks of search6.py. It was not put through two rules that decide whether a star
is judged at all:
- the scatter rule: 4% or less around the smooth curve without a cliff (search3.py, search4.py);
- the rule against changes between visits: 3% or more and 5 times the uncertainty, in either detector.
Both are measured against a curve that has no cliff in it, so a deep cliff can trip them.

Three counts are printed for every cutoff and depth:
1. as printed in test 07: the two rules not applied (this must give the numbers of fake_cliffs6.py again);
2. the search as it stood in tests 02 to 07: both rules applied;
3. the search with rule 9 (search7.py): a star that fails the scatter rule is let in if its scatter around its
   best curve is 4% or less, and must then clear the bar of the stars let in. Here the best curve is the best of
   the three trial cutoffs next to the fake one, which can only undercount.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search2, search3, search4, search6, search7
from fake_cliffs6 import HOT_CAP, CUTS, CUTS_HOT, DEPTHS

if os.environ.get('FAKE_DEPTHS'):          # deeper cliffs than the standard table: FAKE_DEPTHS=0.3,0.4,0.5 FAKE_STARS=1000 FAKE_TAG=_deep
    DEPTHS = tuple(float(v) for v in os.environ['FAKE_DEPTHS'].split(','))
STARS = int(os.environ.get('FAKE_STARS', 3000))
TAG = os.environ.get('FAKE_TAG', '')
_R = {}


def init(name, cuts):
    search2.init(name)
    z = np.load(os.path.join(P.out_dir(name), 'search6_groups.npz'))
    _R.update({k: z[k] for k in z.files})
    _R['cuts'] = cuts
    _R['row'] = {int(s): i for i, s in enumerate(z['hot_star'])}


def changed(vis, res, t, d, keep):
    """The rule against changes between visits, for one star: the lines of search3.star and search4.prepare."""
    lab = vis.visits(t); lev = {}
    for v in np.unique(lab):
        for dd in (1, 2):
            kk = (lab == v) & (d == dd) & keep
            if kk.sum() >= vis.MIN:
                lev[(v, dd)] = (100 * np.median(res[kk]), 100 * 1.2533 * np.std(res[kk]) / np.sqrt(kk.sum()))
    vs = sorted(v for v in set(v for v, _ in lev) if (v, 1) in lev and (v, 2) in lev)[:search3.MAXV]
    if len(vs) < 2:
        return False
    for dd in (1, 2):
        best, x_, e_ = 0.0, np.nan, np.nan
        for a in range(len(vs)):
            for b in range(a + 1, len(vs)):
                x = lev[(vs[b], dd)][0] - lev[(vs[a], dd)][0]; ex = np.hypot(lev[(vs[b], dd)][1], lev[(vs[a], dd)][1])
                sig = abs(x) / ex if ex > 0 else 0.0
                if sig > best:
                    best, x_, e_ = sig, x, ex
        if best > 0 and abs(x_) >= 5 * e_ and abs(x_) >= 3:
            return True
    return False


def star(args):
    s_, a, b, g = args
    G = search2._G; step, vis = G['step'], G['visits']
    r = G['rows'][a:b]
    det, mjd = G['img']['det'][r['img']], G['img']['mjd'][r['img']]
    k, _ = search2.clean(r, det)
    w, f, d, t = r['wave'][k].astype(float), r['f5'][k].astype(float), det[k].astype(float), mjd[k].astype(float)
    f3 = r['f3'][k].astype(float)
    cuts = _R['cuts']
    hr = _R['row'].get(int(s_)) if g == search3.GROUPS else None
    mid = _R['hot_M'][hr] if hr is not None else _R['mid'][g]
    inn = _R['hot_I'][hr] if hr is not None else _R['inner'][g]
    shape = (len(DEPTHS), len(cuts))
    sc = np.full(shape, np.nan); aside = np.zeros(shape, bool); void = np.zeros(shape, bool); chg = np.zeros(shape, bool)
    s0 = np.full(shape, np.nan); sb = np.full(shape, np.nan)
    for ic, c in enumerate(cuts):
        j0 = int(np.argmin(abs(search3.GRID - c)))
        for idp, dp in enumerate(DEPTHS):
            fi = f * np.where(w < c, 1 - dp, 1.0)
            try:
                o = step.fit(w, fi, d)
                s0[idp, ic] = 100 * o['rms']
                chg[idp, ic] = changed(vis, fi / o['base'] / (1 + o['join'] * (d == 2)) - 1, t, d, o['keep'])
                ev = search4.brief(w, d, t, fi / (o['base'] + o['med'] * o['join'] * (d == 2)) - 1)
                aside[idp, ic] = bool(ev[3]) or bool(ev[4])
            except Exception:
                pass
            zz = []; cmid = np.nan; low = np.inf
            for j in (j0 - 1, j0, j0 + 1):
                cc = search3.GRID[j]
                if ((w >= cc - search3.LOCAL) & (w < cc)).sum() < search3.NEED or ((w >= cc) & (w < cc + search3.LOCAL)).sum() < search3.NEED or not np.isfinite(mid[j]):
                    zz = None; break
                try:
                    q = step.fit(w, fi, d, cc)
                except Exception:
                    zz = None; break
                if not (np.isfinite(q['cliff']) and q['cliff_err'] > 0):
                    zz = None; break
                zz.append((100 * q['cliff'] - mid[j]) / np.hypot(100 * q['cliff_err'], inn[j]))
                low = min(low, 100 * q['rms'])
                if j == j0:
                    cmid = 100 * float(q['cliff'])
            if zz is not None:
                sc[idp, ic] = np.median(zz)
                sb[idp, ic] = min(low, s0[idp, ic]) if np.isfinite(s0[idp, ic]) else low
                if sc[idp, ic] >= search6.MINS:
                    try:
                        why, _ = search6.checks(step, w, fi, f3 * np.where(w < c, 1 - dp, 1.0), d, float(search3.GRID[j0]), cmid)
                    except Exception:
                        why = 'x'
                    void[idp, ic] = bool(why)
    return s_, sc, aside, void, chg, s0, sb


def run(name, hot):
    from multiprocessing import Pool
    out = P.out_dir(name)
    ref = np.load(os.path.join(out, 'search6_groups.npz'))
    rows = np.load(os.path.join(out, 'rows.npy'), mmap_mode='r')
    col = np.array(rows['star'])
    if hot:
        pick = np.where(ref['judged_group'] == search3.GROUPS)[0]
        if len(pick) > HOT_CAP:
            pick = np.sort(np.random.default_rng(7).choice(pick, HOT_CAP, replace=False))
    else:
        pick = np.random.default_rng(7).choice(len(ref['judged_star']), min(STARS, len(ref['judged_star'])), replace=False)
    jobs = []
    for o in pick:
        s_ = int(ref['judged_star'][o])
        jobs.append((s_, int(np.searchsorted(col, s_)), int(np.searchsorted(col, s_, side='right')), int(ref['judged_group'][o])))
    cuts = CUTS_HOT if hot else CUTS
    with Pool(6, initializer=init, initargs=(name, cuts)) as pool:
        res = list(pool.imap_unordered(star, jobs, chunksize=50))
    zone = [[i for i, (lo, up) in enumerate(ref['zones']) if lo - 1e-9 <= c < up - 1e-9][0] for c in cuts]
    common = np.maximum(ref['zone_bar'], ref['ref_bar'])[zone]
    b7 = np.load(os.path.join(P.out_dir(sys.argv[2] if hot else 'kepler'), 'search7_bars.npz'))
    p = {k: np.array([r[i] for r in res]) for i, k in enumerate(('star', 'score', 'aside', 'void', 'changed', 's0', 'sb'))}
    p.update(cuts=cuts, common=common, let_in=np.maximum(common, b7['let_in'][zone]))
    return p


def counts(p):
    over = (p['score'] >= p['common'][None, None, :]) & ~p['aside'] & ~p['void']
    steady = p['s0'] <= search7.LIMIT
    printed = over
    stood = over & steady & ~p['changed']
    rule9 = stood | ((p['score'] >= p['let_in'][None, None, :]) & ~p['aside'] & ~p['void'] & ~steady & (p['sb'] <= search7.LIMIT) & ~p['changed'])
    return printed, stood, rule9, ~steady, p['changed'], ~steady & (p['sb'] <= search7.LIMIT)


def table(found, cuts, fmt='%5.0f%% '):
    print('   hidden   ' + '  '.join('%.2f um' % c for c in cuts))
    for idp, dp in enumerate(DEPTHS):
        print('   %3.0f%%     ' % (100 * dp) + '  '.join(fmt % (100 * found[:, idp, ic].mean()) for ic in range(len(cuts))))


def report(packs, head):
    cuts = packs[0]['cuts']
    parts = [counts(p) for p in packs]
    printed, stood, rule9, noisy, chg, back = (np.concatenate([q[i] for q in parts]) for i in range(6))
    print(head % len(printed))
    print('\n1. share in which a sharp fake cliff is found, as printed in test 07 (scatter rule and change-between-visits rule not applied to the faked star)')
    table(printed, cuts)
    print('\n2. the search as it stood in tests 02 to 07: both rules applied')
    table(stood, cuts)
    print('\n3. the search with rule 9: a star over the scatter limit is let in if a cliff brings its scatter back to 4% or less, and must clear the bar of the stars let in')
    table(rule9, cuts)
    print('\nshare of the faked stars whose scatter around the curve without a cliff is above 4% (the rule as it stood threw these out)')
    table(noisy, cuts, '%5.1f%% ')
    print('\nof all faked stars: over the limit and brought back to 4% or less by the cliff fit')
    table(back, cuts, '%5.1f%% ')
    print('\nshare of the faked stars that the rule against changes between visits sets aside')
    table(chg, cuts, '%5.1f%% ')


def main():
    if sys.argv[1] == 'hot':
        packs = [run(n, True) for n in sys.argv[2:]]
        report(packs, '%d hot stars of ' + ', '.join(sys.argv[2:]) + '; bars: the higher of the patch\'s own and the common one')
        return
    name = sys.argv[1]
    p = run(name, False)
    np.savez_compressed(os.path.join(P.out_dir(name), 'fake_cliffs7%s.npz' % TAG), star=p['star'], score=p['score'], aside=p['aside'], void=p['void'], changed=p['changed'], scatter0=p['s0'],
                        scatter_best=p['sb'], cuts=np.array(p['cuts']), depths=np.array(DEPTHS), bar=p['common'], bar_let_in=p['let_in'])
    report([p], '%d real stars of ' + name + '; bars by cutoff: ' + ', '.join('%.1f' % b for b in p['common']) + '; for stars let in by rule 9: ' + ', '.join('%.1f' % b for b in p['let_in']))


if __name__ == '__main__':
    main()
