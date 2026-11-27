#!/usr/bin/env python3
"""search4.py: the cliff search of search3.py with three more rules. Written 18 November 2026.

    python extra/search4.py events kepler north mid cap2 cap3 cap4 cap5     # per star: brief changes of brightness
    python extra/search4.py judge kepler north mid cap2 cap3 cap4 cap5      # scores, bars, lists

Needs `search3.py <name> scan` for every patch named: the cliff depths at the 75 trial cutoffs are taken from there
unchanged. The first patch named sets the bars the other patches are held against.

Why a fourth version. The second look of test 03 at the five stars above the bar found three things the search
had no rule for. The rules below were fixed before any new score was looked at.

1. Brief changes. Three of the five stars were pairs of stars caught in an eclipse: three or four exposures in a
   row, minutes apart, a quarter low, at neighbouring wavelengths. With the free step at the join of the detectors
   the fit read that notch as a cliff. A run of high exposures fools the fit the same way on the other side of the
   join. New rule: a star is set aside and listed if a run of its exposures is low, or high, while the same star is
   normal at the same wavelengths on other days.
   - An exposure is low if the star is fainter in it than its own smooth curve by the threshold or more. The
     threshold is 6%, or 4 times the star's scatter around that curve if that is more.
   - A run is a row of kept exposures in order of time, each low, no more than 0.1 days from one to the next:
     3 exposures or more, or 2 that are low by twice the threshold.
   - The run counts only if the same star is normal at those wavelengths on other days. Each exposure of the run
     is compared with the star's own kept images within 0.025 micrometres of it, in the same detector, taken
     more than half a day earlier or later. At least 2 exposures of the run must be lower than the middle of
     their own such images by the threshold or more.
   A cliff that is always there fails the last test: on other days the star is just as dim at those wavelengths.
   So does a band in the star's own spectrum. fake_cliffs4.py puts every fake cliff through this rule too, so a
   cliff lost to it shows. Runs of high exposures are treated the same way, mirrored.
   The rule took three forms on 18 November. The first defined "low" against the images of other days and
   asked for two such images per exposure: it missed one of the three known eclipsing pairs, whose two eclipses
   fell on the same wavelengths and served as each other's comparison. The second pooled the images of other
   days over the whole run: the fake cliffs showed that it set aside 8 to 14% of cliffs hiding 20% at 1.45
   micrometres, because the smooth curve bends at the red end and the pooled images were not like for like.
   This is the third. The first change was made before any score was seen; the second after the scores and the
   fake cliffs of the second form had been printed, and it is recorded in test 04.
2. Hot stars. Stars with a Gaia colour BP-RP below 0.25 have a step of their own near 0.86 micrometres. They are
   0.2% of the stars and were judged against cooler stars. Now they form a colour group of their own, pooled over
   all patches named, because one patch holds too few of them. The other stars are put into 20 groups by colour
   within their patch, as before.
3. The brightness limit drops from 110 to 90 mJy: stars just under 110 gave single low exposures.

Everything else is as in search3.py: the rules for single images, the 75 trial cutoffs, 1.04 to 1.15 micrometres
left out, a cliff must hold at three neighbouring cutoffs, stars that changed between visits are set aside, and
the bar of a zone is the highest score a real star reached there plus half a point, at least 5.
"""
import csv, os, sys, time, warnings
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search2
from search3 import GRID, LEFT_OUT, GROUPS, ZONES, MAXV, rob, pairs

BRIGHT = 90.0                     # mJy
HOT = 0.25                        # BP-RP below this: the hot stars' own group, number GROUPS
WIN, AWAY, GAP = 0.025, 0.5, 0.1  # micrometres, days, days
FLOOR, NSIG = 0.06, 4.0
NONE = (np.nan,) * 6
ADMIT = None                     # set by search7.py (20 November); None leaves this search exactly as it was


def brief(w, d, t, res):
    """Brief changes of one star. w, d, t, res: wavelength, detector, time (MJD) and brightness against the star's own
    smooth curve, one entry per kept image. Returns: the number of images, the star's scatter, the threshold, the
    runs of low images, the runs of high images, and the number of runs that could not be checked for lack of
    images of other days. A run is (images, images of the run that are low against other days, middle of the
    run, mean MJD, shortest wavelength, longest wavelength)."""
    ok = np.isfinite(t) & np.isfinite(res)
    o = np.argsort(t[ok]); w, d, t, res = w[ok][o], d[ok][o], t[ok][o], res[ok][o]
    n = len(w)
    sd = float(rob(res)); thr = max(FLOOR, NSIG * sd)
    found, unchecked = [], 0
    for sign in (-1.0, 1.0):
        v = sign * res
        beyond = v >= thr
        runs, i = [], 0
        while i < n:
            if not beyond[i]:
                i += 1; continue
            j = i
            while j + 1 < n and beyond[j + 1] and t[j + 1] - t[j] <= GAP:
                j += 1
            sl = np.arange(i, j + 1)
            if len(sl) >= 3 or (v[sl] >= 2 * thr).sum() >= 2:
                have = proof = 0
                for s in sl:                        # like for like: each exposure of the run against the star's images of other days at its own wavelength
                    c = (abs(w - w[s]) <= WIN) & (abs(t - t[s]) > AWAY) & (d == d[s])
                    if c.any():
                        have += 1
                        proof += v[s] - np.median(v[c]) >= thr
                if have < 2:
                    unchecked += 1
                elif proof >= 2:
                    runs.append((len(sl), int(proof), float(np.median(res[sl])), float(t[sl].mean()), float(w[sl].min()), float(w[sl].max())))
            i = j + 1
        found.append(runs)
    return n, sd, thr, found[0], found[1], unchecked


def residuals(step, w, f, d):
    """Brightness of every image against the star's smooth curve (no cliff in it, the join left free)."""
    o = step.fit(w, f, d)
    return f / (o['base'] + o['med'] * o['join'] * (d == 2)) - 1


def star(args):
    s_, a, b = args
    G = search2._G
    r = G['rows'][a:b]
    det, mjd = G['img']['det'][r['img']], G['img']['mjd'][r['img']]
    k, _ = search2.clean(r, det)
    if k.sum() < 40:
        return None
    w, f, d, t = r['wave'][k].astype(float), r['f5'][k].astype(float), det[k].astype(float), mjd[k].astype(float)
    try:
        res = residuals(G['step'], w, f, d)
    except Exception:
        return None
    n, sd, thr, dim, bri, unchecked = brief(w, d, t, res)
    strongest = lambda runs: max(runs, key=lambda q: q[0] * abs(q[2])) if runs else NONE
    return (s_, n, sd, thr, len(dim), len(bri), unchecked) + tuple(strongest(dim)) + tuple(strongest(bri))


def events(name):
    from multiprocessing import Pool
    out = P.out_dir(name)
    stars = np.load(os.path.join(out, 'search3.npz'))['star']
    rows = np.load(os.path.join(out, 'rows.npy'), mmap_mode='r')
    col = np.array(rows['star'])
    a, b = np.searchsorted(col, stars), np.searchsorted(col, stars, side='right')
    jobs = [(int(s), int(x), int(y)) for s, x, y in zip(stars, a, b)]
    t0 = time.time()
    with Pool(6, initializer=search2.init, initargs=(name,)) as pool:
        res = sorted(r for r in pool.imap_unordered(star, jobs, chunksize=200) if r is not None)
    tab = np.array([r[1:] for r in res], float)
    np.savez_compressed(os.path.join(out, 'search4_events.npz'), star=np.array([r[0] for r in res]), images=tab[:, 0], scatter=tab[:, 1], threshold=tab[:, 2],
                        dim_runs=tab[:, 3], bright_runs=tab[:, 4], unchecked=tab[:, 5], dim=tab[:, 6:12], bright=tab[:, 12:18])
    print('%s: %d stars looked through in %.0f s; with a run of low exposures %d, with a run of high ones %d; with a run that could not be checked against other days %d' % (
        name, len(res), time.time() - t0, int((tab[:, 3] > 0).sum()), int((tab[:, 4] > 0).sum()), int((tab[:, 5] > 0).sum())), flush=True)


def prepare(name):
    """One patch: which stars are clean, which changed between visits, which changed briefly. Prints that part."""
    out = P.out_dir(name)
    z = np.load(os.path.join(out, 'search3.npz'))
    d = {k: z[k] for k in z.files}
    e = np.load(os.path.join(out, 'search4_events.npz'))
    at = np.clip(np.searchsorted(e['star'], d['star']), 0, len(e['star']) - 1); have = e['star'][at] == d['star']
    dim = np.where(have[:, None], e['dim'][at], np.nan); bri = np.where(have[:, None], e['bright'][at], np.nan)
    thr = np.where(have, e['threshold'][at], np.nan); nd = np.where(have, e['dim_runs'][at], 0); nb = np.where(have, e['bright_runs'][at], 0); nu = np.where(have, e['unchecked'][at], 0)
    col = d['bp'] - d['rp']
    k = (d['images'] >= 70) & (d['mjy'] >= 6) & (d['mjy'] <= BRIGHT) & np.isfinite(col) & (d['scatter'] <= 4)
    crowd = np.median(d['f75'][k]) + 3 * rob(d['f75'][k]); n1 = k.sum(); k &= d['f75'] <= crowd
    if ADMIT is not None:           # search7.py: stars whose scatter is above 4% only because the curve it is measured around has no cliff
        k |= (d['images'] >= 70) & (d['mjy'] >= 6) & (d['mjy'] <= BRIGHT) & np.isfinite(col) & (d['f75'] <= crowd) & ADMIT(name, d)
    idx = np.where(k)[0]
    print('\n' + '=' * 30 + ' ' + name + ' ' + '=' * 30)
    print('%d stars scanned; %d bright and steady enough (6 to %.0f mJy); %d clean after dropping crowded ones (7x7 over 5x5 above %.3f)' % (len(col), n1, BRIGHT, len(idx), crowd))

    # ---- changes between visits, as in search3.py
    L = d['levels'][idx]; l1, e1, l2, e2, tv = L[:, 0], L[:, 1], L[:, 2], L[:, 3], L[:, 4]
    two = np.isfinite(l1).sum(1) >= 2
    d1, s1, a1, b1 = pairs(l1, e1); d2, s2, a2, b2 = pairs(l2, e2)
    r = np.arange(len(idx))
    d2_same = l2[r, b1] - l2[r, a1]; s2_same = np.hypot(e2[r, b1], e2[r, a1])
    d1_same = l1[r, b2] - l1[r, a2]; s1_same = np.hypot(e1[r, b2], e1[r, a2])
    big1 = two & (abs(d1) >= 5 * s1) & (abs(d1) >= 4); big2 = two & (abs(d2) >= 5 * s2) & (abs(d2) >= 4)
    blue_only = big1 & (abs(d2_same) + 2 * s2_same <= 0.5 * abs(d1))
    red_only = big2 & (abs(d1_same) + 2 * s1_same <= 0.5 * abs(d2))
    changed = two & (((abs(d1) >= 5 * s1) & (abs(d1) >= 3)) | ((abs(d2) >= 5 * s2) & (abs(d2) >= 3)))
    print('changes between visits: %d clean stars with two visits or more; changed by 3%% or more and 5 times the uncertainty in either detector: %d (%.2f%%), set aside' % (
        two.sum(), changed.sum(), 100 * changed.sum() / max(two.sum(), 1)))
    print('   detector 1 changed by 4%% or more and detector 2 held still: %d; the mirror case: %d' % (blue_only.sum(), red_only.sum()))
    with open(os.path.join(out, 'search4_changes.csv'), 'w', newline='') as fh:
        wr = csv.writer(fh); wr.writerow(['source_id', 'ra', 'dec', 'rp', 'bp_rp', 'mjy', 'scatter_pct', 'kind', 'change_pct', 'err_pct', 'other_detector_pct', 'other_err_pct', 'mjd_a', 'mjd_b'])
        for lab, sel, dd, ss, oo, so, aa, bb in (('detector 1 only', blue_only, d1, s1, d2_same, s2_same, a1, b1), ('detector 2 only', red_only, d2, s2, d1_same, s1_same, a2, b2)):
            for o in np.where(sel)[0]:
                i = idx[o]
                wr.writerow([d['source_id'][i], round(float(d['ra'][i]), 6), round(float(d['dec'][i]), 6), round(float(d['rp'][i]), 3), round(float(col[i]), 3), round(float(d['mjy'][i]), 2),
                             round(float(d['scatter'][i]), 2), lab, round(float(dd[o]), 2), round(float(ss[o]), 2), round(float(oo[o]), 2), round(float(so[o]), 2), round(float(tv[o, aa[o]]), 1),
                             round(float(tv[o, bb[o]]), 1)])

    # ---- brief changes (new)
    bd, bb_ = nd[idx] > 0, nb[idx] > 0
    brief_ = bd | bb_
    print('brief changes: %d clean stars set aside (%.2f%%): a run of low exposures in %d, a run of high ones in %d, both in %d; %d of them also changed between visits' % (
        brief_.sum(), 100 * brief_.sum() / len(idx), bd.sum(), bb_.sum(), (bd & bb_).sum(), (brief_ & changed).sum()))
    tm = np.sort(dim[idx[bd], 3])
    lone = np.ones(len(tm), bool)
    if len(tm) > 1:
        gap = np.diff(tm); lone[1:] &= gap > 0.02; lone[:-1] &= gap > 0.02
    print('   runs of low exposures that share their time (within half an hour) with another star\'s run, which would point at the exposures and not at the star: %d of %d' % ((~lone).sum(), len(tm)))
    print('   stars left in with a run that could not be checked, for lack of normal images of other days at those wavelengths: %d' % int(((nu[idx] > 0) & ~brief_).sum()))
    strength = np.where(bd, dim[idx, 0] * abs(dim[idx, 2]), 0)
    print('   the strongest runs of low exposures:')
    for o in np.argsort(-strength)[:min(8, int(bd.sum()))]:
        i = idx[o]
        print('      %-20d RP %5.2f colour %5.2f %6.1f mJy: %d exposures %.0f%% low around MJD %.2f, %.2f to %.2f um%s' % (
            d['source_id'][i], d['rp'][i], col[i], d['mjy'][i], dim[i, 0], -100 * dim[i, 2], dim[i, 3], dim[i, 4], dim[i, 5], '; ' + str(int(nd[i])) + ' runs' if nd[i] > 1 else ''))
    with open(os.path.join(out, 'search4_brief.csv'), 'w', newline='') as fh:
        wr = csv.writer(fh)
        wr.writerow(['source_id', 'ra', 'dec', 'rp', 'bp_rp', 'mjy', 'scatter_pct', 'threshold_pct', 'low_runs', 'low_images', 'low_images_compared', 'low_middle_pct', 'low_mjd', 'low_um_from', 'low_um_to',
                     'high_runs', 'high_images', 'high_images_compared', 'high_middle_pct', 'high_mjd', 'high_um_from', 'high_um_to', 'also_changed_between_visits'])
        for o in np.argsort(-np.maximum(strength, np.where(bb_, bri[idx, 0] * abs(bri[idx, 2]), 0))):
            if not brief_[o]:
                break
            i = idx[o]
            f_ = lambda q: ['' if not np.isfinite(q[0]) else int(q[0]), '' if not np.isfinite(q[0]) else int(q[1]), '' if not np.isfinite(q[0]) else round(100 * q[2], 1),
                            '' if not np.isfinite(q[0]) else round(q[3], 3), '' if not np.isfinite(q[0]) else round(q[4], 3), '' if not np.isfinite(q[0]) else round(q[5], 3)]
            wr.writerow([d['source_id'][i], round(float(d['ra'][i]), 6), round(float(d['dec'][i]), 6), round(float(d['rp'][i]), 3), round(float(col[i]), 3), round(float(d['mjy'][i]), 2),
                         round(float(d['scatter'][i]), 2), round(100 * float(thr[i]), 1), int(nd[i])] + f_(dim[i]) + [int(nb[i])] + f_(bri[i]) + [int(changed[o])])

    idx = idx[~changed & ~brief_]
    depth, err = 100 * d['depth'][idx].astype(float), 100 * d['err'][idx].astype(float)
    return {'name': name, 'out': out, 'd': d, 'idx': idx, 'col': col[idx], 'hot': col[idx] < HOT, 'depth': depth, 'err': err, 'ok': np.isfinite(depth) & np.isfinite(err) & (err > 0),
            'aside_changed': int(changed.sum()), 'aside_brief': int((brief_ & ~changed).sum())}


def middle(depth, err, ok):
    """Middle depth and the spread that belongs to the stars themselves, per cutoff, for one group of stars."""
    mid, inn = np.full(len(GRID), np.nan), np.full(len(GRID), np.nan)
    for j in range(len(GRID)):
        m = ok[:, j]
        if m.sum() < 50:
            continue
        v = depth[m, j]
        mid[j] = np.median(v)
        inn[j] = np.sqrt(max(rob(v) ** 2 - np.median(err[m, j]) ** 2, 0.0))
    return mid, inn


def score(p, mid_hot, inn_hot):
    depth, err, ok, col, hot = p['depth'], p['err'], p['ok'], p['col'], p['hot']
    edges = np.quantile(col[~hot], np.linspace(0, 1, GROUPS + 1)); edges[-1] += 1e-6
    grp = np.where(hot, GROUPS, np.clip(np.digitize(col, edges) - 1, 0, GROUPS - 1))
    mid = np.full((GROUPS + 1, len(GRID)), np.nan); inn = np.full((GROUPS + 1, len(GRID)), np.nan)
    mid[GROUPS], inn[GROUPS] = mid_hot, inn_hot
    for g in range(GROUPS):
        m = grp == g
        mid[g], inn[g] = middle(depth[m], err[m], ok[m])
    with np.errstate(all='ignore'):
        zrel = np.where(ok, (depth - mid[grp]) / np.sqrt(err ** 2 + inn[grp] ** 2), np.nan)
    zrel[:, (GRID >= LEFT_OUT[0] - 1e-9) & (GRID <= LEFT_OUT[1] + 1e-9)] = np.nan
    zs = np.full(zrel.shape, np.nan)
    trio = np.stack([zrel[:, :-2], zrel[:, 1:-1], zrel[:, 2:]])
    full = np.isfinite(trio).all(0)
    zs[:, 1:-1] = np.where(full, np.median(np.where(np.isfinite(trio), trio, 0), 0), np.nan)
    has = np.isfinite(zs).any(1)
    low = np.where(np.isfinite(zs), zs, -np.inf)
    p['score'] = np.where(has, low.max(1), np.nan); p['jbest'] = np.where(has, low.argmax(1), 0)
    p['ztop'] = np.array([low[:, (GRID >= lo - 1e-9) & (GRID < up - 1e-9)].max(1) for lo, up in ZONES]).T      # per star and zone; -inf where the star cannot be judged
    p['jzone'] = np.array([np.where(np.isfinite(low[:, (GRID >= lo - 1e-9) & (GRID < up - 1e-9)].max(1)), low[:, (GRID >= lo - 1e-9) & (GRID < up - 1e-9)].argmax(1), 0)
                           + int(np.where((GRID >= lo - 1e-9))[0][0]) for lo, up in ZONES]).T
    p['zone_top'] = p['ztop'].max(0); p['own_bar'] = np.maximum(5.0, p['zone_top'] + 0.5)
    p.update(zs=zs, has=has, grp=grp, mid=mid, inn=inn, edges=edges)


def line(p, o, j):
    d, i = p['d'], p['idx'][o]
    near = ' '.join('%+.0f' % p['depth'][o, jj] if 0 <= jj < len(GRID) and np.isfinite(p['depth'][o, jj]) else '.' for jj in range(j - 2, j + 3))
    return '   %-20d %6.2f %6.2f %6.0f %5.1f %7.1f %4d %5.1f | %6.2f %+7.1f %5.1f %+7.1f %6.1f | %s' % (
        d['source_id'][i], d['rp'][i], p['col'][o], d['teff'][i], d['logg'][i], d['mjy'][i], d['images'][i], d['scatter'][i], GRID[j], p['depth'][o, j], p['err'][o, j], p['mid'][p['grp'][o], j],
        p['zs'][o, j], near)


HEAD = '   %-20s %6s %6s %6s %5s %7s %4s %5s | %6s %7s %5s %7s %6s | %s' % ('Gaia DR3', 'RP', 'BP-RP', 'teff', 'logg', 'mJy', 'img', 'scat%', 'cut um', 'cliff%', '+-', 'group%', 'score',
                                                                           'depth at cut-0.02 .. cut+0.02, %')


def judge(names, show=25):
    packs = [prepare(n) for n in names]
    hd, he, ho = (np.concatenate([p[k][p['hot']] for p in packs]) for k in ('depth', 'err', 'ok'))
    mid_hot, inn_hot = middle(hd, he, ho)
    print('\nhot stars (BP-RP below %.2f), all patches together: %d; by patch: %s. They can be judged at %d of the %d cutoffs' % (
        HOT, len(hd), ', '.join('%s %d' % (p['name'], p['hot'].sum()) for p in packs), int(np.isfinite(mid_hot).sum()), len(GRID)))
    for c in (0.84, 0.86, 0.88, 0.90, 0.95, 1.00, 1.20, 1.45):
        j = int(np.argmin(abs(GRID - c)))
        print('   at %.2f um: their middle depth %+.1f%%, their own spread %.1f%%' % (GRID[j], mid_hot[j], inn_hot[j]))
    for p in packs:
        score(p, mid_hot, inn_hot)
    ref = packs[0]['own_bar']
    for p in packs:
        d, idx, zs, has, sc, jb = p['d'], p['idx'], p['zs'], p['has'], p['score'], p['jbest']
        v = sc[has]
        print('\n' + '-' * 30 + ' ' + p['name'] + ' ' + '-' * 30)
        print('cliffs: %d stars judged (%d of them hot). A typical star can be judged at %d of the %d cutoffs. Uncertainty of a cliff in one star: %.1f%% at the median' % (
            has.sum(), int((p['hot'] & has).sum()), int(np.median(np.isfinite(zs).sum(1))), len(GRID), np.nanmedian(p['err'])))
        print('score against look-alikes: median %.1f, 99%% of stars below %.1f, 99.9%% below %.1f, highest %.1f' % (np.median(v), np.percentile(v, 99), np.percentile(v, 99.9), v.max()))
        print('   at or above 4: %d   5: %d   6: %d   7: %d   8: %d' % tuple(int((v >= t).sum()) for t in (4, 5, 6, 7, 8)))
        for zi, (lo, up) in enumerate(ZONES):
            print('   cutoffs %.2f to %.2f um: highest score %.1f, own bar %.1f, bar of %s %.1f; stars at or above 5: %d; above the bar of %s: %d' % (
                lo, up, p['zone_top'][zi], p['own_bar'][zi], names[0], ref[zi], int((p['ztop'][:, zi] >= 5).sum()), names[0], int((p['ztop'][:, zi] >= ref[zi]).sum()) if p is not packs[0] else 0))
        neg = np.where(has, np.where(np.isfinite(zs), zs, np.inf).min(1), np.nan)
        print('   the other side (blue side brighter, which no swarm gives): at or below -5: %d   -6: %d   -7: %d' % tuple(int((neg[has] <= -t).sum()) for t in (5, 6, 7)))
        p['flag'] = (p['ztop'] >= ref[None, :]).any(1) if p is not packs[0] else np.zeros(len(idx), bool)
        np.savez(os.path.join(p['out'], 'search4_groups.npz'), edges=p['edges'], hot=HOT, mid=p['mid'], inner=p['inn'], judged_star=d['star'][idx][has], judged_group=p['grp'][has],
                 judged_mjy=d['mjy'][idx][has], zone_bar=p['own_bar'], ref_bar=ref, zones=np.array(ZONES))
        np.savez_compressed(os.path.join(p['out'], 'search4_scores.npz'), source_id=d['source_id'][idx][has], bp_rp=p['col'][has], mjy=d['mjy'][idx][has], group=p['grp'][has], score=sc[has],
                            cutoff=GRID[jb[has]], zone_score=p['ztop'][has], zone_cutoff=GRID[p['jzone'][has]])
        order = np.argsort(-np.where(has, sc, -np.inf))
        with open(os.path.join(p['out'], 'search4.csv'), 'w', newline='') as fh:
            wr = csv.writer(fh)
            wr.writerow(['source_id', 'ra', 'dec', 'rp', 'bp_rp', 'teff', 'logg', 'mjy', 'images', 'scatter_pct', 'f7_over_f5', 'score', 'cutoff_um', 'cliff_pct', 'cliff_err_pct', 'group_middle_pct', 'hot_group'])
            for o in order[:2000]:
                i = idx[o]; j = jb[o]
                wr.writerow([d['source_id'][i], round(float(d['ra'][i]), 6), round(float(d['dec'][i]), 6), round(float(d['rp'][i]), 3), round(float(p['col'][o]), 3), d['teff'][i], d['logg'][i],
                             round(float(d['mjy'][i]), 2), int(d['images'][i]), round(float(d['scatter'][i]), 2), round(float(d['f75'][i]), 3), round(float(sc[o]), 2), GRID[j],
                             round(float(p['depth'][o, j]), 2), round(float(p['err'][o, j]), 2), round(float(p['mid'][p['grp'][o], j]), 2), int(p['hot'][o])])
        print('the %d highest:' % show); print(HEAD)
        for o in order[:show]:
            print(line(p, o, jb[o]))

    print('\n' + '=' * 30 + ' all patches ' + '=' * 30)
    print('bars, set by %s (highest score there plus half a point, at least 5): %s' % (names[0], ', '.join('%.2f to %.2f um: %.1f' % (lo, up, b) for (lo, up), b in zip(ZONES, ref))))
    print('%-8s %8s %8s %8s | %s | %s' % ('patch', 'judged', 'changed', 'brief', 'highest score by zone', 'stars above the bars of ' + names[0]))
    for p in packs:
        print('%-8s %8d %8d %8d | %s | %s' % (p['name'], p['has'].sum(), p['aside_changed'], p['aside_brief'], '  '.join('%5.1f' % t for t in p['zone_top']), '-' if p is packs[0] else str(int(p['flag'].sum()))))
    print('total judged: %d; set aside for a change between visits: %d; set aside for a brief change alone: %d' % (
        sum(int(p['has'].sum()) for p in packs), sum(p['aside_changed'] for p in packs), sum(p['aside_brief'] for p in packs)))
    print('\nstars above the bars of %s, zone by zone (each needs a second look before anything is said about it):' % names[0]); print('   patch   ' + HEAD)
    n = 0
    for p in packs[1:]:
        for o in np.where(p['flag'])[0]:
            for zi in range(len(ZONES)):
                if p['ztop'][o, zi] >= ref[zi]:
                    print('   %-7s' % p['name'] + line(p, o, int(p['jzone'][o, zi]))); n += 1
    if not n:
        print('   none')
    print('\nthe stars that hold the bars in %s:' % names[0]); print(HEAD)
    p = packs[0]
    for zi in range(len(ZONES)):
        o = int(np.argmax(p['ztop'][:, zi]))
        print(line(p, o, int(p['jzone'][o, zi])))


if __name__ == '__main__':
    if sys.argv[1] == 'events':
        for name_ in sys.argv[2:]:
            events(name_)
    else:
        judge(sys.argv[2:])
