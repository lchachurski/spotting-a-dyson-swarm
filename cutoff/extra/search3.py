#!/usr/bin/env python3
"""search3.py: the cliff search with each star judged against stars of its own kind. Written 17 November 2026.

    python extra/search3.py kepler_interim scan      # per star: cliff depth and its uncertainty at every trial cutoff
    python extra/search3.py kepler_interim judge     # compare with look-alikes, score, list

Why a third version. The first two scored a star by its own fit alone. Two things then top the list that are not
cliffs: features every star of that temperature has (hydrogen lines in hot stars, bands in red stars), and fits
that go wild where a star has few images (a gap in wavelength, the join between the detectors).

scan, per star (images chosen by the stricter rules of search2.py):
- the cliff depth and its uncertainty at 75 trial cutoffs, 0.82 to 1.56 micrometres;
- a trial cutoff counts only if the star has at least 6 images within 0.15 micrometres on each side of it.

judge, over all clean stars (70 or more images, 6 to 140 mJy, scatter up to 4%, not crowded):
- stars are put into 20 groups of equal size by Gaia colour (BP minus RP);
- at every trial cutoff the group's middle depth is taken off, so a feature the whole group shares counts for nothing;
- what is left is divided by the star's own uncertainty and the group's own spread combined;
- trial cutoffs from 1.04 to 1.15 micrometres are left out (the join, and the helium glow of the upper atmosphere);
- a cliff must hold at three neighbouring cutoffs: the score at a cutoff is the middle one of its own value and its
  two neighbours'. A real cliff does not vanish when the cutoff moves by 0.01 micrometres; a fit gone wild does.
- the star's score is the highest such value. Positive means the blue side is dimmer.

Changes between visits are judged in the same run: a star is listed if detector 1 (bluer than 1.1 micrometres)
changed by 4% or more and 5 times its uncertainty while detector 2 stayed within a quarter of that.
"""
import csv, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search2

GRID = np.round(np.arange(0.82, 1.561, 0.01), 3)
LOCAL, NEED = 0.15, 6
MAXV = 6                     # visits kept per star
BRIGHT = 110.0               # mJy; above this, overflow of the detector starts to bend the spectra
LEFT_OUT = (1.04, 1.15)
GROUPS = 20
ZONES = ((0.82, 0.92), (0.92, 1.04), (1.15, 1.35), (1.35, 1.57))    # each zone has its own natural look-alikes, so its own bar
rob = lambda v: 1.4826 * np.median(abs(v - np.median(v)))


def star(args):
    s_, a, b = args
    G = search2._G
    step, vis = G['step'], G['visits']
    r = G['rows'][a:b]
    det, mjd = G['img']['det'][r['img']], G['img']['mjd'][r['img']]
    k, n0 = search2.clean(r, det)
    if k.sum() < 40 or (det[k] == 1).sum() < 15 or (det[k] == 2).sum() < 15:
        return None
    w, f, d, t = r['wave'][k].astype(float), r['f5'][k].astype(float), det[k].astype(float), mjd[k]
    med = float(np.median(f))
    if not (3e3 <= med <= 140e3):
        return None
    try:
        o = step.fit(w, f, d)
        depth, err = np.full(len(GRID), np.nan, 'f4'), np.full(len(GRID), np.nan, 'f4')
        for j, c in enumerate(GRID):
            if ((w >= c - LOCAL) & (w < c)).sum() < NEED or ((w >= c) & (w < c + LOCAL)).sum() < NEED:
                continue
            q = step.fit(w, f, d, c)
            if np.isfinite(q['cliff']) and q['cliff_err'] > 0:
                depth[j], err[j] = q['cliff'], q['cliff_err']
    except Exception:
        return None
    res = f / o['base'] / (1 + o['join'] * (d == 2)) - 1
    lab = vis.visits(t); lev = {}
    for v in np.unique(lab):
        for dd in (1, 2):
            kk = (lab == v) & (d == dd) & o['keep']
            if kk.sum() >= vis.MIN:
                lev[(v, dd)] = (np.median(res[kk]), 1.2533 * np.std(res[kk]) / np.sqrt(kk.sum()), np.mean(t[kk]))
    vs = sorted(v for v in set(v for v, _ in lev) if (v, 1) in lev and (v, 2) in lev)[:MAXV]
    vz = np.full((5, MAXV), np.nan)
    for i_, v in enumerate(vs):
        vz[:, i_] = (100 * lev[(v, 1)][0], 100 * lev[(v, 1)][1], 100 * lev[(v, 2)][0], 100 * lev[(v, 2)][1], lev[(v, 1)][2])
    return (s_, int(k.sum()), n0, med / 1e3, 100 * o['rms'], 100 * o['join'], 100 * o['join_err'], float(np.nanmedian(r['f7'][k] / f)), len(vs), vz, depth, err)


def scan(name):
    from multiprocessing import Pool
    out = P.out_dir(name); cat = P.load_catalogue(name)
    lim = None
    p = os.path.join(out, 'complete_below_dec.txt')
    if os.path.exists(p):
        t = open(p).read().strip(); lim = None if t == 'None' else float(t)
    rows = np.load(os.path.join(out, 'rows.npy'), mmap_mode='r')
    stars, first = np.unique(rows['star'], return_index=True); last = np.append(first[1:], len(rows))
    jobs = [(int(s), int(a), int(b)) for s, a, b in zip(stars, first, last) if b - a >= 40 and (lim is None or cat['dec'][s] <= lim)]
    t0 = time.time()
    with Pool(6, initializer=search2.init, initargs=(name,)) as pool:
        res = [r for r in pool.imap_unordered(star, jobs, chunksize=200) if r is not None]
    idx = np.array([r[0] for r in res])
    np.savez_compressed(os.path.join(out, 'search3.npz'), star=idx, source_id=cat['source_id'][idx], ra=cat['ra'][idx], dec=cat['dec'][idx], rp=cat['phot_rp_mean_mag'][idx],
                        bp=cat['phot_bp_mean_mag'][idx], g=cat['phot_g_mean_mag'][idx], teff=cat['teff_gspphot'][idx], logg=cat['logg_gspphot'][idx],
                        images=np.array([r[1] for r in res]), images_before=np.array([r[2] for r in res]), mjy=np.array([r[3] for r in res]), scatter=np.array([r[4] for r in res]),
                        join=np.array([r[5] for r in res]), join_err=np.array([r[6] for r in res]), f75=np.array([r[7] for r in res]), visits=np.array([r[8] for r in res]),
                        levels=np.array([r[9] for r in res], float), depth=np.array([r[10] for r in res]), err=np.array([r[11] for r in res]), grid=GRID)
    print('scan: %d stars tried, %d kept, %.0f s%s' % (len(jobs), len(res), time.time() - t0, '' if lim is None else ' (stars south of declination %.1f)' % lim))


def pairs(l, e):
    """For every star: the pair of visits with the most significant change. Returns change, its uncertainty, and the two visit numbers."""
    n = len(l); best = np.zeros(n); d = np.full(n, np.nan); de = np.full(n, np.nan); ia = np.zeros(n, int); ib = np.zeros(n, int)
    for a in range(MAXV):
        for b in range(a + 1, MAXV):
            x = l[:, b] - l[:, a]; ex = np.hypot(e[:, b], e[:, a])
            sig = np.where(np.isfinite(x) & (ex > 0), abs(x) / np.where(ex > 0, ex, 1), 0)
            m = sig > best
            best[m], d[m], de[m], ia[m], ib[m] = sig[m], x[m], ex[m], a, b
    return d, de, ia, ib


def judge(name, show=25):
    out = P.out_dir(name)
    z = np.load(os.path.join(out, 'search3.npz'))
    d = {k: z[k] for k in z.files}
    col = d['bp'] - d['rp']
    k = (d['images'] >= 70) & (d['mjy'] >= 6) & (d['mjy'] <= BRIGHT) & np.isfinite(col) & (d['scatter'] <= 4)
    crowd = np.median(d['f75'][k]) + 3 * rob(d['f75'][k]); n1 = k.sum(); k &= d['f75'] <= crowd
    idx = np.where(k)[0]
    print('%d stars scanned; %d bright and steady enough (6 to %.0f mJy); %d clean after dropping crowded ones (7x7 over 5x5 above %.3f)' % (len(col), n1, BRIGHT, len(idx), crowd))

    # ---- changes between visits
    L = d['levels'][idx]; l1, e1, l2, e2, tv = L[:, 0], L[:, 1], L[:, 2], L[:, 3], L[:, 4]
    two = np.isfinite(l1).sum(1) >= 2
    d1, s1, a1, b1 = pairs(l1, e1); d2, s2, a2, b2 = pairs(l2, e2)
    r = np.arange(len(idx))
    d2_same = l2[r, b1] - l2[r, a1]; s2_same = np.hypot(e2[r, b1], e2[r, a1])       # detector 2 over the pair where detector 1 moved most
    d1_same = l1[r, b2] - l1[r, a2]; s1_same = np.hypot(e1[r, b2], e1[r, a2])
    big1 = two & (abs(d1) >= 5 * s1) & (abs(d1) >= 4); big2 = two & (abs(d2) >= 5 * s2) & (abs(d2) >= 4)
    blue_only = big1 & (abs(d2_same) + 2 * s2_same <= 0.5 * abs(d1))
    red_only = big2 & (abs(d1_same) + 2 * s1_same <= 0.5 * abs(d2))
    changed = two & (((abs(d1) >= 5 * s1) & (abs(d1) >= 3)) | ((abs(d2) >= 5 * s2) & (abs(d2) >= 3)))
    print('\nchanges between visits: %d clean stars with two visits or more' % two.sum())
    print('   changed by 3%% or more and 5 times the uncertainty in either detector: %d stars (%.2f%%). They are left out of the cliff ranking below, because a star that' % (changed.sum(), 100 * changed.sum() / two.sum()))
    print('   changes between visits shows false cliffs: its colours were photographed at different times.')
    print('   detector 1 (bluer than 1.1 um) changed by 4%% or more: %d; detector 2 by 4%% or more: %d' % (big1.sum(), big2.sum()))
    print('   detector 1 changed and detector 2 held still (at most half as much, allowing for its uncertainty): %d' % blue_only.sum())
    print('   the mirror case, detector 2 changed and detector 1 held still: %d' % red_only.sum())
    for lab, sel, dd, ss, oo, so, aa, bb in (('detector 1 only', blue_only, d1, s1, d2_same, s2_same, a1, b1), ('detector 2 only', red_only, d2, s2, d1_same, s1_same, a2, b2)):
        print('   %s, the most significant:' % lab)
        for o in np.argsort(-np.where(sel, abs(dd) / np.where(ss > 0, ss, 1), 0))[:min(8, int(sel.sum()))]:
            i = idx[o]
            print('      %-20d RP %5.2f colour %5.2f %6.1f mJy scatter %.1f%%: %+5.1f +- %.1f%% against %+5.1f +- %.1f%% in the other detector, visits around MJD %.0f and %.0f' % (
                d['source_id'][i], d['rp'][i], col[i], d['mjy'][i], d['scatter'][i], dd[o], ss[o], oo[o], so[o], tv[o, aa[o]], tv[o, bb[o]]))
    with open(os.path.join(out, 'search3_changes.csv'), 'w', newline='') as fh:
        wr = csv.writer(fh); wr.writerow(['source_id', 'ra', 'dec', 'rp', 'bp_rp', 'mjy', 'scatter_pct', 'kind', 'change_pct', 'err_pct', 'other_detector_pct', 'other_err_pct', 'mjd_a', 'mjd_b'])
        for lab, sel, dd, ss, oo, so, aa, bb in (('detector 1 only', blue_only, d1, s1, d2_same, s2_same, a1, b1), ('detector 2 only', red_only, d2, s2, d1_same, s1_same, a2, b2)):
            for o in np.where(sel)[0]:
                i = idx[o]
                wr.writerow([d['source_id'][i], round(float(d['ra'][i]), 6), round(float(d['dec'][i]), 6), round(float(d['rp'][i]), 3), round(float(col[i]), 3), round(float(d['mjy'][i]), 2),
                             round(float(d['scatter'][i]), 2), lab, round(float(dd[o]), 2), round(float(ss[o]), 2), round(float(oo[o]), 2), round(float(so[o]), 2), round(float(tv[o, aa[o]]), 1),
                             round(float(tv[o, bb[o]]), 1)])

    # ---- cliffs, without the stars that changed
    keep = ~changed
    idx = idx[keep]
    depth, err = 100 * d['depth'][idx].astype(float), 100 * d['err'][idx].astype(float)
    ok = np.isfinite(depth) & np.isfinite(err) & (err > 0)
    edges = np.quantile(col[idx], np.linspace(0, 1, GROUPS + 1)); edges[-1] += 1e-6
    grp = np.clip(np.digitize(col[idx], edges) - 1, 0, GROUPS - 1)
    zrel = np.full(depth.shape, np.nan)
    mid = np.full((GROUPS, len(GRID)), np.nan); inn = np.full((GROUPS, len(GRID)), np.nan)
    for g in range(GROUPS):
        m = grp == g
        for j in range(len(GRID)):
            mm = m & ok[:, j]
            if mm.sum() < 50:
                continue
            v = depth[mm, j]
            mid[g, j] = np.median(v); s = rob(v)
            inner = np.sqrt(max(s ** 2 - np.median(err[mm, j]) ** 2, 0.0)); inn[g, j] = inner
            zrel[mm, j] = (v - mid[g, j]) / np.sqrt(err[mm, j] ** 2 + inner ** 2)
    zrel[:, (GRID >= LEFT_OUT[0] - 1e-9) & (GRID <= LEFT_OUT[1] + 1e-9)] = np.nan
    zs = np.full(zrel.shape, np.nan)
    trio = np.stack([zrel[:, :-2], zrel[:, 1:-1], zrel[:, 2:]])
    full = np.isfinite(trio).all(0)
    zs[:, 1:-1] = np.where(full, np.median(np.where(np.isfinite(trio), trio, 0), 0), np.nan)
    has = np.isfinite(zs).any(1)
    score = np.where(has, np.nanmax(np.where(np.isfinite(zs), zs, -np.inf), 1), np.nan)
    jbest = np.where(has, np.nanargmax(np.where(np.isfinite(zs), zs, -np.inf), 1), 0)
    v = score[has]
    print('\ncliffs: %d stars judged. A typical star can be judged at %d of the %d cutoffs. Uncertainty of a cliff in one star: %.1f%% at the median' % (has.sum(), int(np.median(np.isfinite(zs).sum(1))), len(GRID),
                                                                                                                                                  np.nanmedian(err)))
    print('score against look-alikes: median %.1f, 99%% of stars below %.1f, 99.9%% below %.1f, highest %.1f' % (np.median(v), np.percentile(v, 99), np.percentile(v, 99.9), v.max()))
    print('   at or above 4: %d   5: %d   6: %d   7: %d   8: %d' % tuple(int((v >= t).sum()) for t in (4, 5, 6, 7, 8)))
    zone_top = []
    for lo, up in ZONES:
        zz = zs[:, (GRID >= lo - 1e-9) & (GRID < up - 1e-9)]
        top = float(np.nanmax(np.where(np.isfinite(zz), zz, -np.inf)))
        zone_top.append(top)
        print('   cutoffs %.2f to %.2f um: highest score %.1f, so the bar there is %.1f; stars at or above 5: %d' % (lo, up, top, max(5.0, top + 0.5), int((np.nanmax(np.where(np.isfinite(zz), zz, -np.inf), 1) >= 5).sum())))
    np.savez(os.path.join(out, 'search3_groups.npz'), edges=edges, mid=mid, inner=inn, judged_star=d['star'][idx], judged_group=grp, judged_mjy=d['mjy'][idx],
             bar=max(5.0, float(v.max()) + 0.5), zone_bar=np.maximum(5.0, np.array(zone_top) + 0.5), zones=np.array(ZONES))
    neg = np.where(has, np.nanmin(np.where(np.isfinite(zs), zs, np.inf), 1), np.nan)
    jneg = np.where(has, np.nanargmin(np.where(np.isfinite(zs), zs, np.inf), 1), 0)
    away = has & ~((GRID[jneg] >= 0.92) & (GRID[jneg] < 1.04))
    print('   the other side (blue side brighter, which no swarm gives): at or below -5: %d   -6: %d   -7: %d; of the -6 ones, %d sit outside 0.92 to 1.04 um, next to the join' % (
        int((neg[has] <= -5).sum()), int((neg[has] <= -6).sum()), int((neg[has] <= -7).sum()), int((neg[away] <= -6).sum())))
    order = np.argsort(-np.where(has, score, -np.inf))
    with open(os.path.join(out, 'search3.csv'), 'w', newline='') as fh:
        wr = csv.writer(fh)
        wr.writerow(['source_id', 'ra', 'dec', 'rp', 'bp_rp', 'teff', 'logg', 'mjy', 'images', 'scatter_pct', 'f7_over_f5', 'score', 'cutoff_um', 'cliff_pct', 'cliff_err_pct', 'group_middle_pct'])
        for o in order[:2000]:
            i = idx[o]; j = jbest[o]
            wr.writerow([d['source_id'][i], round(float(d['ra'][i]), 6), round(float(d['dec'][i]), 6), round(float(d['rp'][i]), 3), round(float(col[i]), 3), d['teff'][i], d['logg'][i],
                         round(float(d['mjy'][i]), 2), int(d['images'][i]), round(float(d['scatter'][i]), 2), round(float(d['f75'][i]), 3), round(float(score[o]), 2), GRID[j],
                         round(float(depth[o, j]), 2), round(float(err[o, j]), 2), round(float(mid[grp[o], j]), 2)])
    print('\nthe %d highest:' % show)
    print('   %-20s %6s %6s %6s %5s %7s %4s %5s | %6s %7s %5s %7s %6s | %s' % ('Gaia DR3', 'RP', 'BP-RP', 'teff', 'logg', 'mJy', 'img', 'scat%', 'cut um', 'cliff%', '+-', 'group%', 'score', 'depth at cut-0.02 .. cut+0.02, %'))
    for o in order[:show]:
        i = idx[o]; j = jbest[o]
        near = ' '.join('%+.0f' % depth[o, jj] if 0 <= jj < len(GRID) and np.isfinite(depth[o, jj]) else '.' for jj in range(j - 2, j + 3))
        print('   %-20d %6.2f %6.2f %6.0f %5.1f %7.1f %4d %5.1f | %6.2f %+7.1f %5.1f %+7.1f %6.1f | %s' % (d['source_id'][i], d['rp'][i], col[i], d['teff'][i], d['logg'][i], d['mjy'][i], d['images'][i],
              d['scatter'][i], GRID[j], depth[o, j], err[o, j], mid[grp[o], j], score[o], near))


if __name__ == '__main__':
    if sys.argv[2] == 'scan':
        scan(sys.argv[1])
    else:
        judge(sys.argv[1])
