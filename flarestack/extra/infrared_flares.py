#!/usr/bin/env python3
"""infrared_flares.py: the infrared in the hours after flares, and dips in the infrared on their own (test 15 of idea 1).

    cd flarestack && .venv/bin/python -I extra/infrared_flares.py            # a few minutes; prints one report

Input: data_ir/all/exposures.npz (made by infrared_all.py: every WISE and NEOWISE single exposure of the stars of the final
search, with the time on the clock of the TESS and Kepler records) and the flare files of the search (out_v3/tess_<id>.npz,
out_kepler/kepler_<id>.npz: the peaks of the flares the search used, the largest of each star, not every flare).

The idea's third sign: collectors that turn edge-on after a flare intercept less light, cool and emit less, so the star with
its swarm gets FAINTER in the infrared for as long as the step in visible light lasts. A flare by itself adds light.

Cuts, per band: magnitude and error present, frame quality above 0, outside the South Atlantic Anomaly, no moonlight flag,
no artefact flag, not blended. Visits: a gap of more than 20 days or a change of the mission's phase starts a new one; a
visit longer than 10 days is cut into pieces of 10 days.

PART B, the flare as the clock. Every good exposure gets a place by the recorded flare peaks of its star:
   the last hour before a peak            left out (the flare may have begun)
   0-1, 1-4, 4-8, 8-12 hours after the most recent peak      the four windows after
   12 to 1 hours before the next peak (and not within 12 hours after one)   the window before
   everything else                        ordinary
The baseline of a piece is the middle value (median) of its exposures that are ordinary or in the window before, at least 4.
An exposure in a window after is compared with that baseline. An exposure in the window before is compared with the middle
value of the other baseline exposures (itself left out), so that it is not compared with itself. Residuals are in percent of
flux; minus = fainter. Each exposure is weighted by 1 / sigma^2, sigma = the larger of its quoted error and the star's own
scatter (1.4826 x the median absolute deviation of all its residuals), not below 0.5%.
The statistic: the weighted mean residual per window over all flares, and its difference from the window before.
Exposures farther than 5 sigma from the baseline are left out of the mean (sigma clipping, a standard method: single
exposures can be off by tens of percent when an asteroid passes or a cosmic ray hits); the mean of all exposures is printed
beside it. Its error: bootstrap over stars (whole stars drawn again with replacement, 2000 times; a standard method).
Control 1: the same with made-up flare times (as many as the star has recorded flares near exposures, put at random times in
its visits of the years in which its flares were recorded; exposures near real flares left out; 500 repeats). The mean of
the difference must be zero and its spread must match the error; the share of repeats below the real value is printed.
Control 2: a planted signal. Every exposure of the 1-to-4-hour window is lowered by 1%; the statistic must return it.

PART A, the infrared alone. Exposures good in both bands; a new piece also after 12 hours without an exposure; pieces with
at least 8 exposures; residuals from the piece's middle value in units of the star's own scatter. A run = 3 or more
exposures in a row (so three hours or more), all lower than 2 scatters at 4.6 micrometres. Counted against the mirrored
count (runs of high values) and against the count after shuffling each piece's exposures in time (a permutation test, a
standard method). A swarm's dip is deeper at 4.6 than at 3.4 micrometres; an eclipse is about equally deep in both.

Both parts are also run with the warm months of the first mission apart (October 2010 to January 2011, after the coolant
ran out): single exposures scatter far more then and make false dips at 4.6 micrometres.

Written on 4 December 2026.
"""
import csv, json, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALL = os.path.join(HERE, 'data_ir', 'all'); POS = os.path.join(HERE, 'data_ir', 'positions')
RNG = np.random.default_rng(15)
BANDS = (('3.4', 'w1', 'e1', 0), ('4.6', 'w2', 'e2', 1), ('12', 'w3', 'e3', 2))
WIN = ('12 to 1 h before', '0 to 1 h after', '1 to 4 h after', '4 to 8 h after', '8 to 12 h after', '1 to 8 h after (two together)', '4 to 12 h after (two together)', '0 to 12 h after (all four)')
FLOOR = 0.5; CLIP = 5.0; NBOOT = 2000; NFAKE = 500; NSHUF = 20
MAG = 100 * np.log(10) / 2.5            # 92.1: a small error in magnitudes, in percent of flux


def pct(dm):
    """Change in percent of flux for a change dm in magnitudes."""
    return 100.0 * (10 ** (-0.4 * dm) - 1.0)


def pieces(k, t, table, gap, maxlen=10.0):
    """Piece number per exposure (rows sorted by star and time)."""
    start = np.r_[True, (np.diff(k) != 0) | (np.diff(t) > gap) | (np.diff(table) != 0)]
    visit = np.cumsum(start) - 1
    t0 = t[np.flatnonzero(start)][visit]
    key = visit.astype(np.int64) * 100000 + np.floor((t - t0) / maxlen).astype(np.int64)
    return np.cumsum(np.r_[True, np.diff(key) != 0]) - 1


def group_median(g, v):
    """Middle value of v per group and the group's size, one of each per row; g is non-decreasing."""
    o = np.lexsort((v, g)); vs = v[o]; gs = g[o]
    st = np.r_[0, np.flatnonzero(np.diff(gs)) + 1]; n = np.diff(np.r_[st, len(gs)])
    med = 0.5 * (vs[st + (n - 1) // 2] + vs[st + n // 2])
    idx = np.cumsum(np.r_[True, np.diff(g) != 0]) - 1
    return med[idx], n[idx]


def windows(t, tp):
    """Window per exposure (-2 left out, -1 ordinary, 0 before, 1 to 4 after), the flare it counts with, hours from its peak."""
    i = np.searchsorted(tp, t, side='right')
    a = np.where(i > 0, (t - tp[np.clip(i - 1, 0, len(tp) - 1)]) * 24.0, np.inf)       # hours since the most recent peak
    b = np.where(i < len(tp), (tp[np.clip(i, 0, len(tp) - 1)] - t) * 24.0, np.inf)     # hours until the next peak
    w = np.full(len(t), -1, np.int8)
    w[(b >= 1.0) & (b < 12.0)] = 0
    w[a < 1.0] = 1; w[(a >= 1.0) & (a < 4.0)] = 2; w[(a >= 4.0) & (a < 8.0)] = 3; w[(a >= 8.0) & (a < 12.0)] = 4
    w[b < 1.0] = -2
    return w, np.where(w >= 1, i - 1, i), np.where(w >= 1, a, -b)


def run_star(t, m, piece, tp):
    """Residuals (percent of flux) of one star's exposures in the windows, and the size of the baseline they were set against."""
    w, fl, dt = windows(t, tp)
    r = np.full(len(t), np.nan); nb = np.zeros(len(t), np.int32)
    for p in np.unique(piece[w >= 0]):
        sel = piece == p
        pool = sel & ((w == -1) | (w == 0)); n = int(pool.sum())
        if n < 4:
            continue
        pm = m[pool]; m0 = np.median(pm); q = sel & (w >= 1)
        r[q] = pct(m[q] - m0); nb[q] = n
        if n >= 5:
            where = np.flatnonzero(pool)
            for j in np.flatnonzero(sel & (w == 0)):
                r[j] = pct(m[j] - np.median(np.delete(pm, np.searchsorted(where, j)))); nb[j] = n - 1
    return w, fl, dt, r, nb


def star_z(w, r, sig, piece, nb):
    """Mean residual of a star's exposures 0 to 8 hours after flares, in units of its error (with the baseline's share)."""
    q = np.isfinite(r) & (w >= 1) & (w <= 3)
    if q.sum() < 3:
        return np.nan, 0, np.nan
    wt = 1.0 / sig[q] ** 2; W = wt.sum(); mean = float((wt * r[q]).sum() / W); var = 1.0 / W; sb = float(np.median(sig))
    for p in np.unique(piece[q]):
        qq = q & (piece == p); var += ((1.0 / sig[qq] ** 2).sum() / W) ** 2 * (1.2533 * sb) ** 2 / nb[qq][0]
    return mean / np.sqrt(var), int(q.sum()), mean


def means(SWR, SW):
    """The eight statistics (five windows and three sums of windows) from sums over stars."""
    with np.errstate(invalid='ignore', divide='ignore'):
        cols = [SWR[..., j] / SW[..., j] for j in range(5)]
        cols.append((SWR[..., 2] + SWR[..., 3]) / (SW[..., 2] + SW[..., 3]))
        cols.append((SWR[..., 3] + SWR[..., 4]) / (SW[..., 3] + SW[..., 4]))
        cols.append(SWR[..., 1:].sum(-1) / SW[..., 1:].sum(-1))
    return np.stack(cols, -1)


def sums(star, w, r, sig, nrec):
    SWR = np.zeros((nrec, 5)); SW = np.zeros((nrec, 5)); wt = 1.0 / sig ** 2
    np.add.at(SWR, (star, w), wt * r); np.add.at(SW, (star, w), wt)
    return SWR, SW


def planck_ratio(lam_um, t1, t2):
    x1, x2 = 14387.77 / (lam_um * t1), 14387.77 / (lam_um * t2)
    return np.expm1(x2) / np.expm1(x1)


def ir_excess(f, tstar, tc, lam_um):
    """Thermal emission of a swarm that takes a share f of the star's light, as a share of the star's light at one wavelength
    (blackbodies; the same formula as paper/paper_numbers.py and extra/infrared_directions.py)."""
    return f * planck_ratio(lam_um, tc, tstar) * (tstar / tc) ** 4


def main():
    t00 = time.time()
    d = np.load(os.path.join(ALL, 'exposures.npz')); D = {a: d[a] for a in d.files}
    stars = {int(r['k']): r for r in csv.DictReader(open(os.path.join(POS, 'positions.csv')))}
    k, t, table = D['k'], D['bmjd'], D['table']
    print('exposures in the table: %d of %d stars' % (len(k), len(np.unique(k))))

    # ------------------------------------------------------------------ the recorded flares
    tps = {}
    for kk, s in stars.items():
        p = os.path.join(HERE, 'out_v3' if s['mission'] == 'tess' else 'out_kepler', '%s_%s.npz' % (s['mission'], s['id']))
        if not os.path.exists(p):
            continue
        z = np.load(p); have = [x for x in ('long_tpeak', 'short_tpeak') if x in z.files]
        if have:
            tps[kk] = np.unique(np.round(np.concatenate([z[x] for x in have]), 4)) + (56999.5 if s['mission'] == 'tess' else 54832.5)
    print('stars with a flare file: %d; flare peaks in them: %d' % (len(tps), sum(len(v) for v in tps.values())))

    # ------------------------------------------------------------------ the cuts
    moon = D['moon'].view('S1').reshape(-1, 4); cc = D['cc'].view('S1').reshape(-1, 4)
    good = []
    for name, mk, ek, j in BANDS:
        steps = (('magnitude and error present', np.isfinite(D[mk]) & np.isfinite(D[ek]) & (D[ek] > 0)),
                 ('frame quality above 0', D['qual'] > 0), ('outside the South Atlantic Anomaly', D['saa'] > 0),
                 ('no moonlight flag in this band', moon[:, j] == b'0'), ('no artefact flag in this band', cc[:, j] == b'0'), ('not blended', D['nb'] == 1))
        g = np.ones(len(k), bool); line = []
        for lab, ok in steps:
            line.append('%s: -%d' % (lab, int((g & ~ok).sum()))); g &= ok
        good.append(g)
        print('cuts at %s micrometres: %s; left: %d exposures of %d stars' % (name, '; '.join(line), int(g.sum()), len(np.unique(k[g]))))
    pcB = pieces(k, t, table, 20.0)

    # ------------------------------------------------------------------ PART B
    print('\n' + '=' * 150 + '\nPART B. THE FLARE AS THE CLOCK: the infrared in the hours before and after recorded flare peaks. Percent of flux, minus = fainter.')
    rows_out = []; zbook = {}; paper = {}                       # paper: the numbers that the paper's figure and text use
    def part_b(rowmask, tag, book):
        for name, mk, ek, j in BANDS:
            g = good[j] & rowmask
            if not g.any():
                continue
            kg = k[g]; tg = t[g]; mg = D[mk][g].astype(np.float64); eg = D[ek][g].astype(np.float64); pg = pcB[g]
            med, n = group_median(pg, mg); res = MAG * (mg - med); res[n < 5] = np.nan
            edges = np.r_[0, np.flatnonzero(np.diff(kg)) + 1, len(kg)]
            recs = []
            for a, b in zip(edges[:-1], edges[1:]):
                kk = int(kg[a]); tp = tps.get(kk)
                if tp is None:
                    continue
                ts = tg[a:b]; w, fl, dt = windows(ts, tp)
                if not (w >= 0).any():
                    continue
                rr = res[a:b]; rr = rr[np.isfinite(rr)]
                s = 1.4826 * np.median(np.abs(rr - np.median(rr))) if len(rr) >= 20 else np.nan
                sig = np.maximum(np.maximum(MAG * eg[a:b], s if np.isfinite(s) else 2.0), FLOOR)
                ncov = int((np.searchsorted(ts, tp + 0.5) > np.searchsorted(ts, tp - 0.5)).sum())
                keep = w == -1                                       # for the made-up flare times: exposures far from every real flare
                pk = pg[a:b][keep]; tk = ts[keep]
                up, first, cnt = np.unique(pk, return_index=True, return_counts=True); okp = cnt >= 5
                p0 = tk[first[okp]]; p1 = tk[first[okp] + cnt[okp] - 1]
                era = (p1 >= tp.min() - 30.0) & (p0 <= tp.max() + 30.0); p0 = p0[era]; p1 = p1[era]      # the years of the star's recorded flares
                recs.append(dict(k=kk, t=ts, m=mg[a:b], sig=sig, piece=pg[a:b], tp=tp, ncov=ncov, keep=keep, p0=p0, p1=p1,
                                 tess=stars[kk]['mission'] == 'tess', bright=bool(np.median(mg[a:b]) < (8.0 if j == 0 else 7.0 if j == 1 else 3.8)), s=s))
            nrec = len(recs)
            if nrec == 0:
                print('\nat %s micrometres: no star has a good exposure within 12 hours of a recorded flare' % name); continue
            tess = np.array([r_['tess'] for r_ in recs]); bright = np.array([r_['bright'] for r_ in recs])

            def stack(plant=0.0):
                st, ww, rr, sg, ff, dd, zz = [], [], [], [], [], [], []
                for i, r_ in enumerate(recs):
                    w, fl, dt, r, nb = run_star(r_['t'], r_['m'] + plant * (windows(r_['t'], r_['tp'])[0] == 2), r_['piece'], r_['tp'])
                    q = np.isfinite(r)
                    st.append(np.full(int(q.sum()), i)); ww.append(w[q]); rr.append(r[q]); sg.append(r_['sig'][q]); ff.append(fl[q]); dd.append(dt[q])
                    zz.append(star_z(w, np.where(np.abs(r) <= CLIP * r_['sig'], r, np.nan), r_['sig'], r_['piece'], nb))
                return np.concatenate(st), np.concatenate(ww).astype(int), np.concatenate(rr), np.concatenate(sg), np.concatenate(ff), np.concatenate(dd), zz

            st, ww, rr, sg, ff, dd, zz = stack()
            ok = np.abs(rr) <= CLIP * sg                                   # the main statistic leaves the wild exposures out
            SWR, SW = sums(st[ok], ww[ok], rr[ok], sg[ok], nrec)
            SWRa, SWa = sums(st, ww, rr, sg, nrec)
            if book:
                zbook[name] = {recs[i]['k']: zz[i] for i in range(nrec)}
            for i_, w_, r_v, s_v, d_v, f_v in zip(*((st, ww, rr, sg, dd, ff) if book else ((),) * 6)):
                rows_out.append((stars[recs[i_]['k']]['mission'], stars[recs[i_]['k']]['id'], name, '%.5f' % recs[i_]['tp'][f_v], '%.3f' % d_v, WIN[w_], '%.3f' % r_v, '%.3f' % s_v))

            # control 1: made-up flare times
            fSWR = np.zeros((NFAKE, nrec, 5)); fSW = np.zeros((NFAKE, nrec, 5)); fz = np.full((NFAKE, nrec), np.nan)
            fSWRa = np.zeros((NFAKE, nrec, 5)); fSWa = np.zeros((NFAKE, nrec, 5))
            for rep in range(NFAKE):
                for i, r_ in enumerate(recs):
                    if len(r_['p0']) == 0 or r_['ncov'] == 0:
                        continue
                    span = r_['p1'] - r_['p0'] + 1.0
                    pick = RNG.choice(len(span), size=r_['ncov'], p=span / span.sum())
                    tf = np.sort(r_['p0'][pick] - 0.5 + RNG.random(r_['ncov']) * span[pick])
                    kp = r_['keep']
                    w, fl, dt, r, nb = run_star(r_['t'][kp], r_['m'][kp], r_['piece'][kp], tf)
                    sk = r_['sig'][kp]; q = np.isfinite(r)
                    if q.any():
                        wt = 1.0 / sk[q] ** 2
                        np.add.at(fSWRa[rep, i], w[q].astype(int), wt * r[q]); np.add.at(fSWa[rep, i], w[q].astype(int), wt)
                        q &= np.abs(r) <= CLIP * sk; wt = 1.0 / sk[q] ** 2
                        np.add.at(fSWR[rep, i], w[q].astype(int), wt * r[q]); np.add.at(fSW[rep, i], w[q].astype(int), wt)
                    fz[rep, i] = star_z(w, np.where(np.abs(r) <= CLIP * sk, r, np.nan), sk, r_['piece'][kp], nb)[0]

            # control 2: a planted drop of 1% in the 1-to-4-hour window
            st2, ww2, rr2, sg2, _, _, _ = stack(plant=-2.5 * np.log10(0.99))
            ok2 = np.abs(rr2) <= CLIP * sg2
            P_SWR, P_SW = sums(st2[ok2], ww2[ok2], rr2[ok2], sg2[ok2], nrec)

            for gname, pick in (('TESS stars', tess), ('TESS stars without the saturated ones', tess & ~bright), ('Kepler stars', ~tess), ('Kepler stars without the saturated ones', ~tess & ~bright)):
                if not pick.any() or ('without' in gname and not (bright & (tess if gname.startswith('TESS') else ~tess)).any()):
                    continue
                sel = pick[st]
                if sel.sum() < 20:
                    print('\n%s, %s micrometres: only %d exposures in the windows of %d stars, too few to add up' % (gname, name, int(sel.sum()), len(np.unique(st[sel])))); continue
                act = np.flatnonzero(pick & (SWa.sum(1) > 0)); na = len(act)
                real = means(SWR[act].sum(0), SW[act].sum(0)); reala = means(SWRa[act].sum(0), SWa[act].sum(0))
                cnt = RNG.multinomial(na, np.full(na, 1.0 / na), size=NBOOT).astype(float)
                bm = means(cnt @ SWR[act], cnt @ SW[act]); be = np.nanstd(bm, 0); bde = np.nanstd(bm - bm[:, [0]], 0)
                bma = means(cnt @ SWRa[act], cnt @ SWa[act]); bdea = np.nanstd(bma - bma[:, [0]], 0)
                fm = means(fSWR[:, pick].sum(1), fSW[:, pick].sum(1)); fd = fm - fm[:, [0]]
                fma = means(fSWRa[:, pick].sum(1), fSWa[:, pick].sum(1)); fda = fma - fma[:, [0]]
                pm = means(P_SWR[act].sum(0), P_SW[act].sum(0))
                print('\n%s%s, %s micrometres: %d stars with good exposures in the windows (saturated among them: %d); sigma per exposure, middle value %.1f%%'
                      % (gname, tag, name, na, int((pick & bright & (SWa.sum(1) > 0)).sum()), np.median(sg[sel])))
                print("   %-30s %9s %9s %6s %5s | %-16s | %-16s | made-up flare times, %d repeats, 'minus before': | all exposures, nothing left out:" % ('window', 'exposures', 'left out', 'flares', 'stars', 'mean, error', "minus 'before'", NFAKE))
                print("   %-30s %9s %9s %6s %5s | %-16s | %-16s |   mean   spread  (16-84%%)/2  share below real      | minus 'before', error, made-up spread" % ('', 'used', 'low/high', '', '', '', ''))
                for wi in range(8):
                    inw = sel & ((ww == wi) if wi < 5 else ((ww == 2) | (ww == 3)) if wi == 5 else ((ww == 3) | (ww == 4)) if wi == 6 else (ww >= 1))
                    nfl = len(set(zip(st[inw & ok].tolist(), ff[inw & ok].tolist())))
                    dreal = real[wi] - real[0]
                    rob = 0.5 * (np.nanpercentile(fd[:, wi], 84) - np.nanpercentile(fd[:, wi], 16)) if wi else np.nan
                    if book:
                        paper.setdefault('%s|%s' % (gname, name), []).append(dict(
                            window=WIN[wi], exposures=int((inw & ok).sum()), flares=nfl, stars=int(len(np.unique(st[inw & ok]))), mean=float(real[wi]), mean_err=float(be[wi]),
                            diff=float(dreal) if wi else 0.0, diff_err=float(bde[wi]) if wi else float(be[0]),
                            made_up_spread=float(np.nanstd(fd[:, wi])) if wi else 0.0, made_up_below=float(np.nanmean(fd[:, wi] <= dreal)) if wi else 0.0))
                    print('   %-30s %9d %4d/%-4d %6d %5d | %+7.3f +- %5.3f | %s | %s | %s'
                          % (WIN[wi], int((inw & ok).sum()), int((inw & ~ok & (rr < 0)).sum()), int((inw & ~ok & (rr > 0)).sum()), nfl, len(np.unique(st[inw & ok])), real[wi], be[wi],
                             ('%+7.3f +- %5.3f' % (dreal, bde[wi])) if wi else '       .        ',
                             ('%+7.3f  %6.3f   %6.3f      %5.1f%%             ' % (np.nanmean(fd[:, wi]), np.nanstd(fd[:, wi]), rob, 100 * np.nanmean(fd[:, wi] <= dreal))) if wi
                             else ('mean of the window itself %+.3f, spread %.3f     ' % (np.nanmean(fm[:, 0]), np.nanstd(fm[:, 0]))),
                             ('%+7.3f +- %5.3f, %5.3f' % (reala[wi] - reala[0], bdea[wi], np.nanstd(fda[:, wi]))) if wi else 'mean %+.3f' % reala[0]))
                print("   planted drop of 1%% in the 1-to-4-hour window: that window's mean moves by %+.3f%% (must be -1), the window before by %+.3f%%" % (pm[2] - real[2], pm[0] - real[0]))
                zs = np.array([zz[i][0] for i in np.flatnonzero(pick)]); zf = fz[:, pick]
                print('   single stars with 3 or more exposures 0 to 8 hours after flares: %d; mean lower than 3 errors: %d, higher than 3 errors: %d; with made-up flare times: %.1f lower and %.1f higher on average (of %.0f stars)'
                      % (int(np.isfinite(zs).sum()), int((zs < -3).sum()), int((zs > 3).sum()), np.nanmean((zf < -3).sum(1)), np.nanmean((zf > 3).sum(1)), np.mean(np.isfinite(zf).sum(1))))
                order = np.argsort(np.where(np.isfinite(zs), -np.abs(zs), 0))[:6]
                for o in order:
                    i = np.flatnonzero(pick)[o]
                    if np.isfinite(zs[o]) and abs(zs[o]) > 3:
                        print('      %s %s: %d exposures, mean %+.2f%%, %.1f errors; own scatter %.1f%%, median magnitude %.2f' % (stars[recs[i]['k']]['mission'], stars[recs[i]['k']]['id'], zz[i][1], zz[i][2], zs[o], recs[i]['s'], np.median(recs[i]['m'])))
            print('   (%s micrometres%s done, %.0f s)' % (name, tag, time.time() - t00), flush=True)
    part_b(np.ones(len(k), bool), '', True)
    with open(os.path.join(os.path.dirname(HERE), 'paper', 'infrared_stack.json'), 'w') as f:
        json.dump(paper, f, indent=1)
    print('\nsingle stars whose mean 0 to 8 hours after flares is off by more than 3 errors in either band (both bands shown; wild exposures left out):')
    flagged = sorted({kk for b_ in ('3.4', '4.6') for kk, v in zbook.get(b_, {}).items() if np.isfinite(v[0]) and abs(v[0]) > 3})
    for kk in flagged:
        cells = []
        for b_ in ('3.4', '4.6'):
            v = zbook.get(b_, {}).get(kk)
            cells.append('%s um: %s' % (b_, ('%2d exposures, mean %+6.2f%%, %+5.1f errors' % (v[1], v[2], v[0])) if v is not None and np.isfinite(v[0]) else 'fewer than 3 exposures          '))
        print('   %-7s %-10s | %s' % (stars[kk]['mission'], stars[kk]['id'], ' | '.join(cells)))
    print('\n' + '-' * 150 + '\nTHE KEPLER STARS AGAIN, the cold and the warm months of the first mission apart (the telescope ran out of coolant on 29 September 2010)')
    part_b((table == 1) | (table == 2), ', cold months (January to September 2010)', False)
    part_b(table == 3, ', warm months (October 2010 to January 2011)', False)
    with open(os.path.join(ALL, 'test15_window_exposures.csv'), 'w', newline='') as f:
        cw = csv.writer(f); cw.writerow(['mission', 'id', 'band_um', 'flare_peak_mjd', 'hours_from_peak', 'window', 'residual_pct', 'sigma_pct']); cw.writerows(rows_out)

    # ------------------------------------------------------------------ PART A
    print('\n' + '=' * 150 + '\nPART A. THE INFRARED ALONE: runs of 3 or more exposures in a row that are all low (or all high) at 4.6 micrometres.')
    both = good[0] & good[1]
    kb, tb, tab = k[both], t[both], table[both]; m1 = D['w1'][both].astype(np.float64); m2 = D['w2'][both].astype(np.float64); qi = D['qi'][both]
    pc = pieces(kb, tb, tab, 0.5)
    med1, n = group_median(pc, m1); med2, _ = group_median(pc, m2)
    r1 = pct(m1 - med1); r2 = pct(m2 - med2); ok = n >= 8
    edges = np.r_[0, np.flatnonzero(np.diff(kb)) + 1, len(kb)]
    s1 = np.full(len(kb), np.nan); s2 = np.full(len(kb), np.nan)
    for a, b in zip(edges[:-1], edges[1:]):
        o = ok[a:b]
        if o.sum() >= 30:
            x1 = r1[a:b][o]; x2 = r2[a:b][o]
            s1[a:b] = 1.4826 * np.median(np.abs(x1 - np.median(x1))); s2[a:b] = 1.4826 * np.median(np.abs(x2 - np.median(x2)))
    use = ok & np.isfinite(s1) & (s1 > 0) & (s2 > 0)
    kb, tb, pc, r1, r2, s1, s2, qi, m2u, tabu = kb[use], tb[use], pc[use], r1[use], r2[use], s1[use], s2[use], qi[use], m2[use], tab[use]
    print('exposures good in both bands: %d; in pieces of 8 or more, of stars with 30 or more such exposures: %d exposures, %d pieces, %d stars' % (int(both.sum()), len(kb), len(np.unique(pc)), len(np.unique(kb))))
    def runs(flag, piece):
        brk = np.r_[True, (np.diff(piece) != 0) | (flag[1:] != flag[:-1])]
        first = np.flatnonzero(brk); length = np.diff(np.r_[first, len(flag)]); isrun = flag[first] & (length >= 3)
        return first[isrun], length[isrun]

    def classes(ii, nn, x1, x2, e1, e2, sign):
        """Per run: mean change in both bands; is it larger at 4.6 (by 2 errors), larger at 3.4, and is it seen at 3.4 at all."""
        c1 = np.r_[0, np.cumsum(x1)]; c2 = np.r_[0, np.cumsum(x2)]
        d2 = (c2[ii + nn] - c2[ii]) / nn; d1 = (c1[ii + nn] - c1[ii]) / nn
        err = np.sqrt((e1[ii] ** 2 + e2[ii] ** 2) / nn); diff = sign * (d2 - d1)        # negative: the change is larger at 4.6
        return d1, d2, diff < -2 * err, diff > 2 * err, sign * d1 < -2 * e1[ii] / np.sqrt(nn)

    def part(mask, label):
        kq, tq, pq, x1, x2, e1, e2, qq, mq = kb[mask], tb[mask], pc[mask], r1[mask], r2[mask], s1[mask], s2[mask], qi[mask], m2u[mask]
        z = x2 / e2
        print('\n%s: %d exposures, %d pieces, %d stars; own scatter per exposure, middle value: %.1f%% at 3.4 and %.1f%% at 4.6 micrometres'
              % (label, len(kq), len(np.unique(pq)), len(np.unique(kq)), np.median(e1), np.median(e2)))
        print('   single exposures lower than 2 scatters at 4.6: %.2f%%; higher: %.2f%% (bell curve: 2.28%% each)' % (100 * np.mean(z < -2), 100 * np.mean(z > 2)))
        out = {}
        for kind, flag, sign in (('low', z < -2, 1.0), ('high', z > 2, -1.0)):
            ii, nn = runs(flag, pq); d1, d2, big46, big34, seen1 = classes(ii, nn, x1, x2, e1, e2, sign)
            cnt = np.array([len(ii), int(seen1.sum()), int((seen1 & big46).sum()), int((seen1 & ~big46).sum()), int((~seen1).sum())], float)
            sh = np.zeros((NSHUF, 5))
            for s_ in range(NSHUF):
                o = np.lexsort((RNG.random(len(pq)), pq)); zs_ = z[o]; fl_ = (zs_ < -2) if sign > 0 else (zs_ > 2)
                i2, n2 = runs(fl_, pq); _, _, b46, _, sn = classes(i2, n2, x1[o], x2[o], e1, e2, sign)
                sh[s_] = len(i2), sn.sum(), (sn & b46).sum(), (sn & ~b46).sum(), (~sn).sum()
            out[kind] = (ii, nn, d1, d2, big46, seen1)
            word = 'deeper' if sign > 0 else 'higher'
            print('   runs of 3 or more %-4s exposures: %4d on %4d stars | seen at 3.4 too: %3d (%s at 4.6: %3d, not %s at 4.6: %3d) | not seen at 3.4: %3d'
                  % (kind.upper(), cnt[0], len(np.unique(kq[ii])), cnt[1], word, cnt[2], word, cnt[3], cnt[4]))
            print('      after shuffling each piece in time (%d times):  %6.1f (spread %4.1f)   | seen at 3.4 too: %5.1f (%4.1f)  (%s at 4.6: %5.1f (%4.1f), not: %5.1f (%4.1f)) | not seen at 3.4: %5.1f (%4.1f)'
                  % (NSHUF, sh[:, 0].mean(), sh[:, 0].std(), sh[:, 1].mean(), sh[:, 1].std(), word, sh[:, 2].mean(), sh[:, 2].std(), sh[:, 3].mean(), sh[:, 3].std(), sh[:, 4].mean(), sh[:, 4].std()))
        per = [np.unique(kq[out[kind][0]], return_counts=True) for kind in ('low', 'high')]
        for kind, (a_, b_) in zip(('low', 'high'), per):
            print('   stars with the most %s runs: ' % kind + ', '.join('%s %s (%d)' % (stars[int(x)]['mission'], stars[int(x)]['id'], y) for x, y in sorted(zip(a_, b_), key=lambda v: -v[1])[:8]))

        def listing(ii, nn, da, db, title, order):
            print('   ' + title)
            print('      %-18s %-10s %4s %5s %6s | %9s %9s | %8s %8s | %6s %7s' % ('star', 'date', 'exp.', 'of', 'hours', 'at 4.6', 'at 3.4', 'scat 4.6', 'scat 3.4', 'mag4.6', 'sharp'))
            for o in order[:10]:
                i, L = int(ii[o]), int(nn[o])
                date = (np.datetime64('1858-11-17') + np.timedelta64(int(tq[i]), 'D')).astype(str)
                print('      %-18s %-10s %4d %5d %6.1f | %+8.1f%% %+8.1f%% | %7.1f%% %7.1f%% | %6.2f %7s'
                      % ('%s %s' % (stars[int(kq[i])]['mission'], stars[int(kq[i])]['id']), date, L, int((pq == pq[i]).sum()), (tq[i + L - 1] - tq[i]) * 24, db[o], da[o], e2[i], e1[i], np.median(mq[i:i + L]),
                         'all' if (qq[i:i + L] == 1).all() else '%d of %d' % (int((qq[i:i + L] == 1).sum()), L)))

        ii, nn, d1, d2, big46, seen1 = out['low']
        sw = np.flatnonzero(seen1 & big46)
        listing(ii[sw], nn[sw], d1[sw], d2[sw], 'the 10 deepest LOW runs seen in both bands and deeper at 4.6 (the sign a warm swarm would give); "of" = exposures in the piece:', np.argsort(d2[sw]))
        gr = np.flatnonzero(seen1 & ~big46)
        listing(ii[gr], nn[gr], d1[gr], d2[gr], 'the 10 deepest LOW runs seen in both bands and not deeper at 4.6 (what an eclipse gives):', np.argsort(d2[gr]))
        hi_, hn, h1, h2, hbig, hseen = out['high']
        hs = np.flatnonzero(hseen)
        listing(hi_[hs], hn[hs], h1[hs], h2[hs], 'the 10 highest HIGH runs seen in both bands:', np.argsort(-h2[hs]))
        return out, (kq, tq)

    out_all, (kq, tq) = part(np.ones(len(kb), bool), 'ALL STARS, ALL YEARS')
    phases = ('NEOWISE, 2013 to 2024', 'first mission, cold, 4 bands (January to August 2010)', 'first mission, 3 bands (August and September 2010)', 'first mission, warm (October 2010 to January 2011)')
    print('\nruns per 100,000 exposures, by phase of the mission (LOW: all, of the swarm sign = seen at 3.4 too and deeper at 4.6 | HIGH: all, mirrored)')
    for ph in range(4):
        n_ = int((tabu == ph).sum()); cells = []
        for kind in ('low', 'high'):
            ii, nn, da, db, big46, seen1 = out_all[kind]; m_ = tabu[ii] == ph
            cells.append('%4d (%6.1f)  %3d (%5.2f)' % (int(m_.sum()), 1e5 * m_.sum() / max(n_, 1), int((m_ & big46 & seen1).sum()), 1e5 * (m_ & big46 & seen1).sum() / max(n_, 1)))
        print('   %-56s %8d exposures | %s | %s' % (phases[ph], n_, cells[0], cells[1]))
    part(tabu != 3, 'ALL STARS, WITHOUT THE WARM MONTHS OF THE FIRST MISSION')
    part(tabu == 3, 'ALL STARS, THE WARM MONTHS ONLY (October 2010 to January 2011)')
    part((s2 < 3.0) & (tabu != 3), 'STARS MEASURED WELL (own scatter at 4.6 micrometres below 3%), WITHOUT THE WARM MONTHS')
    with open(os.path.join(ALL, 'test15_runs.csv'), 'w', newline='') as f:
        cw = csv.writer(f); cw.writerow(['kind', 'mission', 'id', 'mjd_start', 'exposures', 'hours', 'change_4.6_pct', 'change_3.4_pct', 'scatter_4.6_pct', 'scatter_3.4_pct', 'seen_at_3.4', 'larger_at_4.6'])
        for kind in ('low', 'high'):
            ii, nn, da, db, big46, seen1 = out_all[kind]
            for o in range(len(ii)):
                i, L = int(ii[o]), int(nn[o])
                cw.writerow([kind, stars[int(kq[i])]['mission'], stars[int(kq[i])]['id'], '%.5f' % tq[i], L, '%.2f' % ((tq[i + L - 1] - tq[i]) * 24), '%.2f' % db[o], '%.2f' % da[o], '%.2f' % s2[i], '%.2f' % s1[i], int(seen1[o]), int(big46[o])])

    # ------------------------------------------------------------------ what a swarm would do at these wavelengths
    print('\n' + '=' * 150 + '\nWHAT A SWARM WOULD DO AT THESE WAVELENGTHS (blackbodies; f = the share of the star\'s light the collectors take, 0.1258% as in the paper\'s example)')
    F = 0.001258
    for ts_ in (3257.0, 4000.0, 5000.0):
        print('   star of %d K' % ts_)
        for lam in (3.4, 4.6, 12.0):
            cells = []
            for tc in (1000.0, 600.0, 300.0):
                gsh = 100 * ir_excess(F, ts_, tc, lam)
                dist = (ts_ / (tc * 2 ** 0.25)) ** 2                    # distance in stellar radii of a flat sheet at this temperature
                gbelt = gsh * (1.0 / dist) * (4 / np.pi)                  # thin belt as tall as the stellar disk, seen from its plane
                cells.append('%4d K: all around %+.3f%% (emission %.3f%% less), belt in its plane %+.3f%% (emission %.3f%% less)' % (tc, 100 * F - gsh, gsh, 100 * F - gbelt, gbelt))
            print('      at %4.1f um | ' % lam + ' | '.join(cells))
    print('   (net change while the collectors are turned, minus = fainter; all around = collectors in every direction; the uncovered star adds f = %.3f%% at every wavelength for an observer who sees the step, and that is included)' % (100 * F))
    print('\ndone in %.0f s' % (time.time() - t00))


if __name__ == '__main__':
    main()
