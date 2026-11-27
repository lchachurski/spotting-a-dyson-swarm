#!/usr/bin/env python3
"""search7.py: the stars that the rule "scatter up to 4%" kept out of the search. Written in the night of 19 to 20 November 2026.

    python extra/search7.py scan kepler north mid cap2 cap3 cap4 cap5       # from the stored measurements, about a minute
    python extra/search7.py judge kepler north mid cap2 cap3 cap4 cap5

Needs everything run_search6.sh needs. The first patch named sets the bars.

Why. Since test 02 a star is judged only if its images scatter by 4% or less around its smooth curve. That curve
has no cliff in it. A star with a deep cliff does not follow such a curve: with a cliff hiding 20% of the light
its scatter rises from about 2% to about 4%, and the rule throws it out before it is judged. The fake cliffs of
tests 02 to 07 never went through this rule, so they could not show it.

Rule 9, fixed before any of these stars was looked at:
- For a star that fails the rule and passes the others (70 images, 6 to 90 mJy, not crowded), the scatter is
  measured again around its best curve: the one without a cliff, or the one with a cliff at any trial cutoff the
  search uses (outside 1.04 to 1.15 micrometres, with 6 images within 0.15 micrometres on each side), whichever
  gives the lowest scatter. A cliff of either sign counts.
- If that scatter is 4% or less, the star is let in.
- A star let in goes through every standing rule (changes between visits, brief changes, Gaia's record, the two
  checks of search6.py) and is scored against the look-alikes of the standing search, which stay as they were.
- The stars let in form a class of their own, because they were chosen for being fitted well by a cliff. Their
  bars are set the way all bars are: by the first patch named, the highest score among its stars let in plus
  half a point, and never below the standing bar of the zone.
"""
import contextlib, csv, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search2, search4, search5, search6
from search3 import GRID, LEFT_OUT, GROUPS, ZONES, LOCAL, NEED, rob

LIMIT = 4.0                      # percent: the scatter rule
GAP = (GRID >= LEFT_OUT[0] - 1e-9) & (GRID <= LEFT_OUT[1] + 1e-9)


def candidates(d):
    """Stars of a scan that fail the scatter rule and pass the other rules of search4.prepare."""
    col = d['bp'] - d['rp']
    k0 = (d['images'] >= 70) & (d['mjy'] >= 6) & (d['mjy'] <= search4.BRIGHT) & np.isfinite(col)
    ks = k0 & (d['scatter'] <= LIMIT)
    crowd = np.median(d['f75'][ks]) + 3 * rob(d['f75'][ks])
    return k0 & (d['scatter'] > LIMIT) & (d['f75'] <= crowd)


def star(args):
    s_, a, b = args
    G = search2._G; step = G['step']
    r = G['rows'][a:b]
    det = G['img']['det'][r['img']]
    k, _ = search2.clean(r, det)
    w, f, d = r['wave'][k].astype(float), r['f5'][k].astype(float), det[k].astype(float)
    try:
        o = step.fit(w, f, d)
    except Exception:
        return None
    rms = np.full(len(GRID), np.nan, 'f4')
    for j, c in enumerate(GRID):
        if GAP[j] or ((w >= c - LOCAL) & (w < c)).sum() < NEED or ((w >= c) & (w < c + LOCAL)).sum() < NEED:
            continue
        try:
            q = step.fit(w, f, d, c)
        except Exception:
            continue
        if np.isfinite(q['cliff']) and q['cliff_err'] > 0:
            rms[j] = 100 * q['rms']
    return s_, 100 * o['rms'], rms


def scan(name):
    from multiprocessing import Pool
    out = P.out_dir(name)
    z = np.load(os.path.join(out, 'search3.npz')); d = {k: z[k] for k in ('star', 'images', 'mjy', 'bp', 'rp', 'scatter', 'f75')}
    stars = d['star'][candidates(d)]
    rows = np.load(os.path.join(out, 'rows.npy'), mmap_mode='r')
    col = np.array(rows['star'])
    a, b = np.searchsorted(col, stars), np.searchsorted(col, stars, side='right')
    t0 = time.time()
    with Pool(6, initializer=search2.init, initargs=(name,)) as pool:
        res = sorted((r for r in pool.imap_unordered(star, [(int(s), int(x), int(y)) for s, x, y in zip(stars, a, b)], chunksize=100) if r is not None), key=lambda r: r[0])
    rms = np.array([r[2] for r in res], 'f4').reshape(len(res), len(GRID)); s0 = np.array([r[1] for r in res])
    with np.errstate(all='ignore'):
        low = np.where(np.isfinite(rms), rms, np.inf)
        best = np.minimum(s0, low.min(1) if len(res) else s0); cut = np.where(low.min(1) < s0, GRID[low.argmin(1)], np.nan) if len(res) else s0
    np.savez_compressed(os.path.join(out, 'search7_scan.npz'), star=np.array([r[0] for r in res]), scatter0=s0, rms=rms, best=best, best_cut=cut)
    print('%s: %d stars kept out by the scatter rule alone, %.0f s; scatter around the best curve at or below %.0f%%: %d' % (name, len(res), time.time() - t0, LIMIT, int((best <= LIMIT).sum())), flush=True)


def admit(name, d):
    z = np.load(os.path.join(P.out_dir(name), 'search7_scan.npz'))
    return np.isin(d['star'], z['star'][z['best'] <= LIMIT]) & (d['scatter'] > LIMIT)


def score_against(q, p, coef, inn_tr, lim):
    """Score the stars of q against the look-alikes of the standing pack p. The lines are those of search5.score."""
    depth, err, ok = q['depth'], q['err'], q['ok']
    grp = np.where(q['hot'], GROUPS, np.clip(np.digitize(q['col'], p['edges']) - 1, 0, GROUPS - 1))
    M, I = p['mid'][grp].copy(), p['inn'][grp].copy()
    tr = q['hot'] & np.isfinite(q['hteff']) & np.isfinite(q['hlogg'])
    fitted = np.isfinite(coef[:, 0])
    if tr.any() and fitted.any():
        pred = search5.design(q['hteff'][tr], q['hlogg'][tr], lim) @ coef[fitted].T
        rows, cols = np.where(tr)[0], np.where(fitted)[0]
        M[np.ix_(rows, cols)] = pred
        I[np.ix_(rows, cols)] = inn_tr[fitted][None, :]
    with np.errstate(all='ignore'):
        zrel = np.where(ok, (depth - M) / np.sqrt(err ** 2 + I ** 2), np.nan)
    zrel[:, GAP] = np.nan
    zs = np.full(zrel.shape, np.nan)
    trio = np.stack([zrel[:, :-2], zrel[:, 1:-1], zrel[:, 2:]])
    full = np.isfinite(trio).all(0)
    zs[:, 1:-1] = np.where(full, np.median(np.where(np.isfinite(trio), trio, 0), 0), np.nan)
    has = np.isfinite(zs).any(1)
    low = np.where(np.isfinite(zs), zs, -np.inf)
    q['score'] = np.where(has, low.max(1), np.nan) if len(zs) else np.zeros(0); q['jbest'] = np.where(has, low.argmax(1), 0) if len(zs) else np.zeros(0, int)
    sel = [(GRID >= lo - 1e-9) & (GRID < up - 1e-9) for lo, up in ZONES]
    q['ztop'] = np.array([low[:, s].max(1) for s in sel]).T.reshape(len(zs), len(ZONES))
    q['jzone'] = np.array([np.where(np.isfinite(low[:, s].max(1)), low[:, s].argmax(1), 0) + int(np.where(s)[0][0]) for s in sel]).T.reshape(len(zs), len(ZONES))
    q.update(zs=zs, has=has, grp=grp, M=M, I=I, tr=tr)


def judge(names, show=12):
    # ---- the standing search, exactly as search6.py runs it
    packs = [search5.prepare(n) for n in names]
    cat = lambda k: np.concatenate([p[k][p['hot']] for p in packs])
    hd, he, ho, ht, hg = cat('depth'), cat('err'), cat('ok'), cat('hteff'), cat('hlogg')
    mid_hot, inn_hot = search4.middle(hd, he, ho)
    coef, inn_tr, lim, nfit = search5.trend(hd, he, ho, ht, hg)
    for p in packs:
        search5.score(p, mid_hot, inn_hot, coef, inn_tr, lim)
        search6.confirm(p)
    ref = packs[0]['own_bar6']

    # ---- the same stars plus the ones rule 9 lets in; only the latter are used below
    print('\n' + '#' * 30 + ' the same once more, with the stars that rule 9 lets in ' + '#' * 30)
    search4.ADMIT = admit
    union = [search5.prepare(n) for n in names]
    search4.ADMIT = None
    with open(os.devnull, 'w') as null, contextlib.redirect_stdout(null):      # prepare() writes its lists of stars set aside; put back those of the standing search
        for n in names:
            search5.prepare(n)
    new = []
    for p, u in zip(packs, union):
        m = u['d']['scatter'][u['idx']] > LIMIT
        q = {k: u[k][m] for k in ('idx', 'col', 'hot', 'depth', 'err', 'ok', 'hteff', 'hlogg', 'hred', 'hcls')}
        q.update(name=u['name'], out=u['out'], d=u['d'])
        q['aside'] = (u['aside_changed'] - p['aside_changed'], u['aside_brief'] - p['aside_brief'], u['aside_variable'] - p['aside_variable'])
        score_against(q, p, coef, inn_tr, lim)
        if len(q['idx']):
            search6.confirm(q)
        else:
            q.update(void=[], ztop6=q['ztop'].copy(), zone_top6=np.full(len(ZONES), -np.inf), own_bar6=np.full(len(ZONES), 5.0), checked=0)
        z = np.load(os.path.join(q['out'], 'search7_scan.npz'))
        q['scan'] = {int(s): (float(a), float(b), float(c)) for s, a, b, c in zip(z['star'], z['scatter0'], z['best'], z['best_cut'])}
        q['n_out'], q['n_in'] = len(z['star']), int((z['best'] <= LIMIT).sum())
        new.append(q)
    bars = np.maximum(ref, new[0]['own_bar6'])

    print('\n' + '=' * 30 + ' search7: the stars that the scatter rule kept out, and that a cliff makes steady ' + '=' * 30)
    for q in new:
        d, idx, has = q['d'], q['idx'], q['has']
        why = {}
        for v in q['void']:
            why[v[5]] = why.get(v[5], 0) + 1
        s0 = np.array([q['scan'][int(s)][0] for s in d['star'][idx]]); sb = np.array([q['scan'][int(s)][1] for s in d['star'][idx]])
        print('\n' + '-' * 30 + ' ' + q['name'] + ' ' + '-' * 30)
        print('%d stars failed the scatter rule alone; around its best curve %d are at or below %.0f%% and are let in' % (q['n_out'], q['n_in'], LIMIT))
        print('   set aside by the standing rules: %d for a change between visits, %d for a brief change, %d for a change in Gaia\'s record; judged: %d' % (q['aside'] + (int(has.sum()),)))
        if not len(idx):
            continue
        v = q['score'][has]
        print('   their scatter: %.1f%% around the curve without a cliff, %.1f%% around the best curve (medians)' % (np.median(s0), np.median(sb)))
        print('   score against the standing look-alikes: median %.1f, highest %.1f; at or above 4: %d   5: %d   6: %d   8: %d   10: %d' % ((np.median(v), v.max()) + tuple(int((v >= t).sum()) for t in (4, 5, 6, 8, 10))))
        print('   %d stars had a score of 4 or more in some zone; %d scores are void: %s' % (q['checked'], len(q['void']), ', '.join('%s %d' % kv for kv in sorted(why.items(), key=lambda kv: -kv[1])) or 'none'))
        for zi, (lo, up) in enumerate(ZONES):
            print('   cutoffs %.2f to %.2f um: highest score that stands %.1f (before the checks %.1f); standing bar %.1f, bar of this class %.1f; above the standing bar %d, above the bar of the class %d' % (
                lo, up, q['zone_top6'][zi], q['ztop'][:, zi].max(), ref[zi], bars[zi], int((q['ztop6'][:, zi] >= ref[zi]).sum()), int((q['ztop6'][:, zi] >= bars[zi]).sum()) if q is not new[0] else 0))
        q['flag'] = (q['ztop6'] >= bars[None, :]).any(1) if q is not new[0] else np.zeros(len(idx), bool)
        top = np.where(np.isfinite(q['ztop6']), q['ztop6'], -np.inf).max(1)
        order = np.argsort(-np.where(has, top, -np.inf))
        void_at = {(v[0], v[1]): v[5] for v in q['void']}
        with open(os.path.join(q['out'], 'search7.csv'), 'w', newline='') as fh:
            wr = csv.writer(fh)
            wr.writerow(['source_id', 'ra', 'dec', 'rp', 'bp_rp', 'mjy', 'images', 'scatter_no_cliff_pct', 'scatter_best_curve_pct', 'cutoff_of_best_curve_um', 'hot_group', 'score', 'cutoff_um', 'cliff_pct',
                         'cliff_err_pct', 'expected_pct', 'score_that_stands', 'void_scores'])
            for o in order:
                if not has[o]:
                    continue
                i = idx[o]; j = int(q['jbest'][o]); sc = q['scan'][int(d['star'][i])]
                wr.writerow([d['source_id'][i], round(float(d['ra'][i]), 6), round(float(d['dec'][i]), 6), round(float(d['rp'][i]), 3), round(float(q['col'][o]), 3), round(float(d['mjy'][i]), 2), int(d['images'][i]),
                             round(sc[0], 2), round(sc[1], 2), '' if not np.isfinite(sc[2]) else round(sc[2], 2), int(q['hot'][o]), round(float(q['score'][o]), 2), GRID[j], round(float(q['depth'][o, j]), 2),
                             round(float(q['err'][o, j]), 2), round(float(q['M'][o, j]), 2), '' if not np.isfinite(top[o]) else round(float(top[o]), 2),
                             '; '.join('%.2f-%.2f: %s' % (ZONES[zi][0], ZONES[zi][1], w_) for (oo, zi), w_ in void_at.items() if oo == o)])
        print('   the %d highest that stand:' % min(show, int(has.sum()))); print(search5.HEAD)
        for o in order[:min(show, int(has.sum()))]:
            zi = int(np.argmax(q['ztop6'][o])); print(search5.line(q, o, int(q['jzone'][o, zi])) + ' | scatter %.1f -> %.1f%%' % q['scan'][int(d['star'][idx[o]])][:2])
    np.savez(os.path.join(P.out_dir(names[0]), 'search7_bars.npz'), standing=ref, let_in=bars, zones=np.array(ZONES))

    print('\n' + '=' * 30 + ' all patches ' + '=' * 30)
    print('standing bars (search6, set by %s): %s' % (names[0], ', '.join('%.2f to %.2f um: %.1f' % (lo, up, b) for (lo, up), b in zip(ZONES, ref))))
    print('bars for the stars let in (set by those of %s, never below the standing bars): %s' % (names[0], ', '.join('%.1f' % b for b in bars)))
    print('%-8s %8s %8s %8s %8s | %-27s | %s' % ('patch', 'kept out', 'let in', 'judged', 'void', 'highest score by zone', 'above the standing bars / above the bars of the class'))
    for q in new:
        n = len(q['idx'])
        print('%-8s %8d %8d %8d %8d | %s | %d / %s' % (q['name'], q['n_out'], q['n_in'], int(q['has'].sum()), len(q['void']), '  '.join('%5.1f' % t for t in q['zone_top6']),
                                                     int((q['ztop6'] >= ref[None, :]).any(1).sum()) if n else 0, '-' if q is new[0] else str(int(q['flag'].sum()) if n else 0)))
    print('total: kept out by the scatter rule alone %d; let in %d; judged %d. Standing search: %d judged' % (
        sum(q['n_out'] for q in new), sum(q['n_in'] for q in new), sum(int(q['has'].sum()) for q in new), sum(int(p['has'].sum()) for p in packs)))
    print('\nstars let in that are above the bars of their class, zone by zone (each needs a second look before anything is said about it):'); print('   patch   ' + search5.HEAD)
    n = 0
    for q in new[1:]:
        if not len(q['idx']):
            continue
        for o in np.where(q['flag'])[0]:
            for zi in range(len(ZONES)):
                if q['ztop6'][o, zi] >= bars[zi]:
                    print('   %-7s' % q['name'] + search5.line(q, o, int(q['jzone'][o, zi])) + ' | scatter %.1f -> %.1f%%' % q['scan'][int(q['d']['star'][q['idx'][o]])][:2]); n += 1
    if not n:
        print('   none')
    print('\nthe stars let in that hold the bars in %s:' % names[0]); print(search5.HEAD)
    q = new[0]
    for zi in range(len(ZONES)):
        if len(q['idx']) and np.isfinite(q['zone_top6'][zi]):
            o = int(np.argmax(q['ztop6'][:, zi]))
            print(search5.line(q, o, int(q['jzone'][o, zi])) + ' | scatter %.1f -> %.1f%%' % q['scan'][int(q['d']['star'][q['idx'][o]])][:2])


if __name__ == '__main__':
    if sys.argv[1] == 'scan':
        for n_ in sys.argv[2:]:
            scan(n_)
    else:
        judge(sys.argv[2:])
