#!/usr/bin/env python3
"""search6.py: the cliff search of search5.py with two checks that until now were made by hand. Written 20 November 2026.

    python extra/search6.py judge kepler north mid cap2 cap3 cap4 cap5

Needs everything search5.py needs. The first patch named sets the bars.

Why a sixth version. The second looks of test 05 found that the two stars above the bars had a cliff that the
fit had made from too few images: the images on either side of the cutoff did not show it. Test 06 found that
in crowded stars the light in the outer part of the measuring box can change while the star's own core holds
still. Both checks are rules now. They were fixed before any new score was looked at.

They apply to a star's highest score in a zone of cutoffs, if that score is 4 or more (the bars are 5 or more,
so lower scores never matter). C is the cliff the fit gave at that cutoff, in percent.

7. The images next to the cutoff. Take the star's images within 0.10 micrometres on either side of the
   cutoff, and their brightness against the star's smooth curve fitted without any cliff. J is the middle on
   the redder side minus the middle on the bluer side, eJ its uncertainty from the star's single-image scatter
   around the curve that has the cliff in it.
   - Fewer than 4 images on either side: the score is void, for lack of images.
   - J + 2 eJ below half of C: the score is void, the images do not show the cliff.
   The rule applies only where the cutoff lies at least 0.15 micrometres from both ends of the star's
   spectrum. Nearer to an end it cannot work, and the score stands unchecked.
8. The star's core. Fit the same cliff at the same cutoff to the brightness in the 3-pixel box (the search uses
   the 5-pixel box). C3 is that cliff, e3 its uncertainty.
   - C3 + 2 e3 below half of C: the score is void, the star's core does not show the cliff.

Rule 7 took three forms on 20 November. The first counted only the images that the smooth fit had kept. The
fake cliffs showed at once that it threw out deep real cliffs (up to 74% of cliffs hiding 20% at 1.45
micrometres): a smooth curve without a cliff treats the images next to a real cliff as outliers and drops
them, and the rule then found "too few images". The second form counts every image and takes middles. Its
fake cliffs showed a second loss: close to an end of the spectrum a smooth curve bends to follow a real step,
so the images on either side no longer show it; a third of deep cliffs at 0.86 micrometres in hot stars were
thrown out. Hence the third form, which leaves cutoffs within 0.15 micrometres of an end unchecked. Both changes
were made after the scores and bars of the form before had been printed; those are kept in
search6_first_form/ and search6_second_form/.

A void score does not count for the bars and cannot put a star above them. The star is still judged in its
other zones. Void scores are listed in search6_void.csv. fake_cliffs6.py puts every fake cliff through the same
two rules, so a real cliff lost to them shows.
"""
import csv, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search2, search4, search5
from search3 import GRID, GROUPS, ZONES, rob

MINS, WIN, NIM, HALF, EDGE = 4.0, 0.10, 4, 0.5, 0.15


def checks(step, w, f5, f3, d, cut, C):
    """Rules 7 and 8 for one star at one cutoff. Returns the reason the score is void, or '' if it stands, and the numbers."""
    try:
        q3 = step.fit(w, f3, d, cut); C3, e3 = 100 * float(q3['cliff']), 100 * float(q3['cliff_err'])
    except Exception:
        C3, e3 = np.nan, np.nan
    bl, rd = (w >= cut - WIN) & (w < cut), (w >= cut) & (w < cut + WIN)
    nb, nr = int(bl.sum()), int(rd.sum()); J = eJ = np.nan
    if cut - w.min() >= EDGE and w.max() - cut >= EDGE:          # rule 7 only away from the ends of the spectrum
        if nb < NIM or nr < NIM:
            return 'too few images next to the cutoff', (nb, nr, np.nan, np.nan, C3, e3)
        o = step.fit(w, f5, d)
        res = 100 * (f5 / o['base'] / (1 + o['join'] * (d == 2)) - 1)
        sc = 100 * float(step.fit(w, f5, d, cut)['rms'])          # the star's scatter around the curve with the cliff in it
        J = float(np.median(res[rd]) - np.median(res[bl])); eJ = 1.2533 * sc * np.sqrt(1.0 / nb + 1.0 / nr)
        if J + 2 * eJ < HALF * C:
            return 'the images next to the cutoff do not show it', (nb, nr, J, eJ, C3, e3)
    if np.isfinite(C3) and C3 + 2 * e3 < HALF * C:
        return "the star's core does not show it", (nb, nr, J, eJ, C3, e3)
    return '', (nb, nr, J, eJ, C3, e3)


def confirm(p):
    search2.init(p['name']); G = search2._G; step = G['step']
    d_, idx = p['d'], p['idx']
    col = np.array(G['rows']['star'])
    todo = np.where(p['has'] & (p['ztop'] >= MINS).any(1))[0]
    void = []
    for o in todo:
        s = int(d_['star'][idx[o]])
        a, b = np.searchsorted(col, s), np.searchsorted(col, s, side='right')
        r = G['rows'][a:b]; det = G['img']['det'][r['img']]
        k, _ = search2.clean(r, det)
        w, f5, f3, d = r['wave'][k].astype(float), r['f5'][k].astype(float), r['f3'][k].astype(float), det[k].astype(float)
        for zi in range(len(ZONES)):
            if p['ztop'][o, zi] < MINS:
                continue
            j = int(p['jzone'][o, zi]); C = float(p['depth'][o, j])
            try:
                why, nums = checks(step, w, f5, f3, d, float(GRID[j]), C)
            except Exception as e:
                why, nums = 'could not be checked (%s)' % type(e).__name__, (0, 0, np.nan, np.nan, np.nan, np.nan)
            if why:
                void.append((o, zi, j, float(p['ztop'][o, zi]), C, why) + nums)
    p['void'] = void
    p['ztop6'] = p['ztop'].copy()
    for v in void:
        p['ztop6'][v[0], v[1]] = -np.inf
    p['zone_top6'] = p['ztop6'].max(0); p['own_bar6'] = np.maximum(5.0, p['zone_top6'] + 0.5)
    p['checked'] = len(todo)


def judge(names, show=12):
    packs = [search5.prepare(n) for n in names]
    cat = lambda k: np.concatenate([p[k][p['hot']] for p in packs])
    hd, he, ho, ht, hg = cat('depth'), cat('err'), cat('ok'), cat('hteff'), cat('hlogg')
    mid_hot, inn_hot = search4.middle(hd, he, ho)
    coef, inn_tr, lim, nfit = search5.trend(hd, he, ho, ht, hg)
    for p in packs:
        search5.score(p, mid_hot, inn_hot, coef, inn_tr, lim)
        confirm(p)
    ref5, ref = packs[0]['own_bar'], packs[0]['own_bar6']
    print('\n' + '=' * 30 + ' search6: scores of 4 and more, checked against the images next to the cutoff and against the star\'s core ' + '=' * 30)
    for p in packs:
        d, idx = p['d'], p['idx']
        why = {}
        for v in p['void']:
            why[v[5]] = why.get(v[5], 0) + 1
        print('\n' + '-' * 30 + ' ' + p['name'] + ' ' + '-' * 30)
        print('%d stars had a score of 4 or more in some zone; %d scores are void: %s' % (p['checked'], len(p['void']), ', '.join('%s %d' % kv for kv in sorted(why.items(), key=lambda kv: -kv[1])) or 'none'))
        for zi, (lo, up) in enumerate(ZONES):
            print('   cutoffs %.2f to %.2f um: highest score %.1f (before the checks %.1f), own bar %.1f, bar of %s %.1f; above the bar of %s: %d' % (
                lo, up, p['zone_top6'][zi], p['zone_top'][zi], p['own_bar6'][zi], names[0], ref[zi], names[0], int((p['ztop6'][:, zi] >= ref[zi]).sum()) if p is not packs[0] else 0))
        p['flag'] = (p['ztop6'] >= ref[None, :]).any(1) if p is not packs[0] else np.zeros(len(idx), bool)
        has = p['has']; hsel = has & p['hot']
        np.savez(os.path.join(p['out'], 'search6_groups.npz'), edges=p['edges'], mid=p['mid'], inner=p['inn'], judged_star=d['star'][idx][has], judged_group=p['grp'][has],
                 judged_mjy=d['mjy'][idx][has], zone_bar=p['own_bar6'], ref_bar=ref, zones=np.array(ZONES), hot_star=d['star'][idx][hsel], hot_M=p['M'][hsel], hot_I=p['I'][hsel])
        with open(os.path.join(p['out'], 'search6_void.csv'), 'w', newline='') as fh:
            wr = csv.writer(fh)
            wr.writerow(['source_id', 'ra', 'dec', 'rp', 'bp_rp', 'mjy', 'images', 'zone_from_um', 'zone_to_um', 'cutoff_um', 'score', 'cliff_pct', 'why_void', 'images_bluer', 'images_redder',
                         'jump_next_to_cutoff_pct', 'jump_err_pct', 'core_cliff_pct', 'core_cliff_err_pct'])
            for v in sorted(p['void'], key=lambda v: -v[3]):
                i = idx[v[0]]
                wr.writerow([d['source_id'][i], round(float(d['ra'][i]), 6), round(float(d['dec'][i]), 6), round(float(d['rp'][i]), 3), round(float(p['col'][v[0]]), 3), round(float(d['mjy'][i]), 2), int(d['images'][i]),
                             ZONES[v[1]][0], ZONES[v[1]][1], GRID[v[2]], round(v[3], 2), round(v[4], 2), v[5], v[6], v[7]] + ['' if not np.isfinite(x) else round(float(x), 2) for x in v[8:12]])
        print('   the highest void scores:')
        for v in sorted(p['void'], key=lambda v: -v[3])[:6]:
            i = idx[v[0]]
            print('      %-20d %5.1f mJy, %3d images: score %.1f at %.2f um, cliff %+.1f%%; %d and %d images next to it, jump %+.1f +- %.1f%%, core cliff %+.1f +- %.1f%%: %s' % (
                d['source_id'][i], d['mjy'][i], d['images'][i], v[3], GRID[v[2]], v[4], v[6], v[7], v[8], v[9], v[10], v[11], v[5]))
        order = np.argsort(-np.where(has, np.where(np.isfinite(p['ztop6']), p['ztop6'], -np.inf).max(1), -np.inf))
        print('   the %d highest that stand:' % show); print(search5.HEAD)
        for o in order[:show]:
            zi = int(np.argmax(p['ztop6'][o])); print(search5.line(p, o, int(p['jzone'][o, zi])))

    print('\n' + '=' * 30 + ' all patches ' + '=' * 30)
    print('bars, set by %s: %s (search5: %s)' % (names[0], ', '.join('%.2f to %.2f um: %.1f' % (lo, up, b) for (lo, up), b in zip(ZONES, ref)), ', '.join('%.1f' % b for b in ref5)))
    print('%-8s %8s %8s %6s | %-27s | %-27s | %s' % ('patch', 'judged', 'checked', 'void', 'highest score by zone', 'before the checks', 'stars above the bars of ' + names[0]))
    for p in packs:
        print('%-8s %8d %8d %6d | %s | %s | %s' % (p['name'], p['has'].sum(), p['checked'], len(p['void']), '  '.join('%5.1f' % t for t in p['zone_top6']), '  '.join('%5.1f' % t for t in p['zone_top']),
                                                 '-' if p is packs[0] else str(int(p['flag'].sum()))))
    print('total judged: %d; scores of 4 and more checked in %d stars; void scores: %d' % (sum(int(p['has'].sum()) for p in packs), sum(p['checked'] for p in packs), sum(len(p['void']) for p in packs)))
    print('\nstars above the bars of %s, zone by zone (each needs a second look before anything is said about it):' % names[0]); print('   patch   ' + search5.HEAD)
    n = 0
    for p in packs[1:]:
        for o in np.where(p['flag'])[0]:
            for zi in range(len(ZONES)):
                if p['ztop6'][o, zi] >= ref[zi]:
                    print('   %-7s' % p['name'] + search5.line(p, o, int(p['jzone'][o, zi]))); n += 1
    if not n:
        print('   none')
    print('\nthe stars that hold the bars in %s:' % names[0]); print(search5.HEAD)
    p = packs[0]
    for zi in range(len(ZONES)):
        o = int(np.argmax(p['ztop6'][:, zi]))
        print(search5.line(p, o, int(p['jzone'][o, zi])))


if __name__ == '__main__':
    judge(sys.argv[2:] if sys.argv[1] == 'judge' else sys.argv[1:])
