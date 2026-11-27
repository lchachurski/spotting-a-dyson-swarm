#!/usr/bin/env python3
"""half_turn.py: is the end of the extra light tied to the star's turn? Written 24 November 2026.

    python extra/half_turn.py out_v3 --id 176980970

The extra light of TIC 176980970 ends 7.5 hours after its big flares, and the star turns once in 14.7 hours.
A bright patch that turns out of sight would end at half a turn without any coincidence. This checks what that
reading predicts, with the search's own flares, groups and record (as hours_before.py):

  A. The turn itself: the period in every stretch of data, how strong the swing is, and whether the true
     period could be twice as long.
  B. Where in the turn each big flare falls (0 = the star at its faintest, its most spotted side towards us).
  C. Each big flare on its own: extra light in the two halves of the step and after it, with the noise of one
     flare from the same recipe at random moments.
  D. The average of the big flares against two shapes: one length for every flare, or lengths spread evenly up
     to half a turn (what a patch at a random place on the star gives).
  E. Does the light come back when a patch would turn into view again? A longer record around each flare, to
     30 hours, with a baseline that does not use the hours in question.
"""
import argparse, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import flarestack as fs, afterglow as ag, vet as V


def wmean(R, lag, a, b, need=0.4):
    sel = (lag > a) & (lag <= b)
    m = np.nanmean(R[:, sel], axis=1)
    m[np.isfinite(R[:, sel]).mean(axis=1) < need] = np.nan
    return m


def stack_long(Y, pk, sb, eb, bw, pre=8.0, post=30.0, c0=24.0, c1=29.5, gap=0.5, mid=None):
    """Rows of 10-minute bins from pre hours before the peak to post hours after it. A straight baseline through
    the hours before the flare and the hours c0 to c1 after it; nothing in between is used for it. With mid=(a, b)
    the baseline runs through the hours a to b and c0 to c1 after the flare instead, and the hours before are not used."""
    k = np.arange(-int(round(pre / bw)), int(round(post / bw)) + 1)
    idx = pk[:, None] + k[None, :]
    y = np.where((idx >= 0) & (idx < len(Y)), Y[np.clip(idx, 0, len(Y) - 1)], np.nan)
    y[(idx >= sb[:, None] - 1) & (idx <= eb[:, None])] = np.nan
    lag = k * bw
    pre_c = idx <= sb[:, None] - 1 - int(round(gap / bw))
    if mid is not None:
        pre_c = np.broadcast_to((lag > mid[0]) & (lag <= mid[1]), idx.shape)
    post_c = np.broadcast_to((lag > c0) & (lag <= c1), idx.shape)
    w = (np.isfinite(y) & (pre_c | post_c)).astype(float)
    ok = ((w * pre_c).sum(1) >= 0.5 * (pre / bw if mid is None else pre_c[0].sum())) & ((w * post_c).sum(1) >= 0.6 * post_c[0].sum())
    X = np.stack([np.ones(len(k)), lag / post], axis=1)
    A = np.einsum('bp,eb,bq->epq', X, w, X) + 1e-9 * np.eye(2)
    beta = np.linalg.solve(A, np.einsum('bp,eb,eb->ep', X, w, np.nan_to_num(y))[..., None])[..., 0]
    return (y - beta @ X.T)[ok], ok, lag


def phase_of(t, f, good, tp, P):
    """Where in the turn a moment falls: 0 at the faintest point of the swing around it, from -0.5 to 0.5.
    A fit of the turn and its first overtone to the flare-free points within 1.5 turns."""
    sel = good & (np.abs(t - tp) <= 1.5 * P)
    if sel.sum() < 300:
        return np.nan, np.nan
    w = 2 * np.pi / P
    M = lambda x: np.stack([np.ones_like(x), np.sin(w * x), np.cos(w * x), np.sin(2 * w * x), np.cos(2 * w * x)], axis=1)
    c = np.linalg.lstsq(M(t[sel] - tp), f[sel], rcond=None)[0]
    x = np.linspace(-P / 2, P / 2, 2001)
    m = M(x) @ c
    return float(-x[np.argmin(m)] / P), float(m.max() - m.min())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out_dir'); ap.add_argument('--id', required=True); ap.add_argument('--cache', default='data')
    a = ap.parse_args()
    mission, w, H, step_ppm, said, score = V.flagged(a.out_dir, a.id, None)
    meta = json.load(open(os.path.join(a.out_dir, '%s_%d.json' % (mission, int(a.id)))))
    t, f, nfiles, mb, rate = V.download_all(mission, a.id, a.cache, False, 'long' if meta.get('cadence_s', 0) > 300 else 'short', ffi=bool(meta.get('files_ffi')))
    S, W, rng = fs.prepare(t, f, mission, pmax_phase=2.5, rate=rate), fs.WINDOWS[w], np.random.default_rng(5)
    fs.set_bin(S['dt'])
    fl, P, good, bw = S['fl'], S['P'], S['good'], fs.BW_H
    rank = np.argsort(-fl[:, 4])
    nbig = max(1, int(round(dict(fs.CLASSES + [('all', 1.0)])[meta['cls']] * len(fl))))
    big, rest = rank[:nbig], rank[nbig:]
    groups = [('biggest', big), ('middle', rest[:len(rest) // 2]), ('smallest', rest[len(rest) // 2:])]
    ends = 24 * (fl[big, 2] - fl[big, 1]); a0 = float(np.median(ends)) + ag.SETTLE
    res, sd, Rn = V.measure(S, f, W, H, a0, big, groups, rng)
    lag = fs.lags(W)
    out = {}
    print('%s %s: %d files, %.0f MB, %d flares; step until %.1f h; one turn %.4f days = %.2f h, half a turn %.2f h' % (mission, a.id, nfiles, mb, len(fl), H, P, 24 * P, 12 * P))

    # ---------------- A. the turn
    print('\nA. The turn, stretch by stretch (flare-free points)')
    per = []
    for c0, c1 in S['cks']:
        g = good[c0:c1]
        if g.sum() < 2000:
            continue
        p, pw = fs.lomb_period(t[c0:c1][g], f[c0:c1][g])
        # power at half and at twice the best period
        from astropy.timeseries import LombScargle
        tb, fb = t[c0:c1][g][::5], f[c0:c1][g][::5]
        ls = LombScargle(tb, fb - fb.mean())
        p2, ph = float(ls.power(1 / (2 * p))), float(ls.power(2 / p))
        lo, hi = np.percentile(fb, [5, 95])
        # do odd and even turns differ? fold at twice the period and compare the two halves
        cyc = np.floor((tb - tb[0]) / p).astype(int); phs = (tb - tb[0]) / p - cyc
        prof = lambda m: np.array([np.median(fb[m & (phs >= i / 12) & (phs < (i + 1) / 12)]) if (m & (phs >= i / 12) & (phs < (i + 1) / 12)).sum() > 5 else np.nan for i in range(12)])
        d = prof(cyc % 2 == 0) - prof(cyc % 2 == 1)
        per.append([float(t[c0]), float(t[c1 - 1] - t[c0]), p, pw, 100 * (hi - lo), p2, ph, 100 * float(np.nanstd(d))])
    per = np.array(per)
    print('   stretches: %d; period %.4f +- %.4f days (median, scatter), from %.4f to %.4f' % (len(per), np.median(per[:, 2]), np.std(per[:, 2]), per[:, 2].min(), per[:, 2].max()))
    print('   strength of the peak (0 to 1): median %.2f, lowest %.2f; swing from 5th to 95th percentile: median %.2f %%, from %.2f to %.2f %%' % (np.median(per[:, 3]), per[:, 3].min(), np.median(per[:, 4]), per[:, 4].min(), per[:, 4].max()))
    print('   power at twice the period: median %.3f; at half the period: median %.3f' % (np.median(per[:, 5]), np.median(per[:, 6])))
    print('   odd turns against even turns, scatter of the difference: median %.3f %% of the star\'s light' % np.median(per[:, 7]))
    out['turn'] = {'P_days': P, 'n_stretches': len(per), 'P_med': float(np.median(per[:, 2])), 'P_sd': float(np.std(per[:, 2])), 'power_med': float(np.median(per[:, 3])), 'swing_pct_med': float(np.median(per[:, 4])),
                   'power_2P': float(np.median(per[:, 5])), 'power_halfP': float(np.median(per[:, 6])), 'odd_even_pct': float(np.median(per[:, 7]))}

    # ---------------- B. where in the turn each flare falls
    ph_all = np.array([phase_of(t, f, good, tp, P)[0] for tp in fl[:, 1]])
    r = res[0]
    i = r['idx'].astype(int)
    ph, amp = np.array([phase_of(t, f, good, tp, P) for tp in fl[i, 1]]).T
    ray = lambda x: (lambda z, n: (float(np.abs(z)), float(np.exp(-n * np.abs(z) ** 2))))(np.nanmean(np.exp(2j * np.pi * x)), int(np.isfinite(x).sum()))
    print('\nB. Where in the turn the flares fall (0 = faintest, most spotted side towards us; -0.25 = that side coming into view; +0.25 = going out of view)')
    print('   all %d flares: clustering %.2f (0 = spread evenly, 1 = all at one point), chance of that much by luck %.2f' % ((np.isfinite(ph_all).sum(),) + ray(ph_all)))
    print('   %d biggest:    clustering %.2f, chance %.2f; in the half facing us (-0.25 to 0.25): %d of %d' % ((len(i),) + ray(ph) + (int((np.abs(ph) <= 0.25).sum()), len(i))))

    # ---------------- C. each big flare on its own
    R = r['R']
    wins = [('1-3 h', 1, 3), ('3-5.25 h', 3, 5.25), ('5.25-7.5 h', 5.25, 7.5), ('7.5-10 h', 7.5, 10)]
    sig = [float(np.nanstd(wmean(Rn, lag, a1, b1))) for _, a1, b1 in wins]
    M = np.array([wmean(R, lag, a1, b1) for _, a1, b1 in wins]).T * 1e6
    print('\nC. Each big flare on its own, ppm (noise of one flare per window: %s)' % ', '.join('%s %.0f' % (wn[0], 1e6 * s) for wn, s in zip(wins, sig)))
    print('   day      size_s  peak_%  turn    swing_%  ' + '  '.join('%10s' % wn[0] for wn in wins))
    rows = []
    for j in np.argsort(ph):
        rows.append([round(float(fl[i[j], 1]), 2), round(float(r['ed'][j])), round(100 * float(r['amp'][j]), 1), None if not np.isfinite(ph[j]) else round(float(ph[j]), 2), None if not np.isfinite(amp[j]) else round(100 * float(amp[j]), 2)] + [None if not np.isfinite(x) else round(float(x)) for x in M[j]])
        print('   %8.2f %5.0f  %5.1f  %+5.2f   %5.2f   ' % tuple(rows[-1][:5]) + '  '.join('%+10.0f' % x if np.isfinite(x) else '       nan' for x in M[j]))
    mean, se = np.nanmean(M, axis=0), np.nanstd(M, axis=0, ddof=1) / np.sqrt(np.isfinite(M).sum(axis=0))
    print('   mean                                      ' + '  '.join('%+10.0f' % x for x in mean))
    print('   +- (scatter between flares / root n)      ' + '  '.join('%10.0f' % x for x in se))
    print('   scatter between flares / noise of one     ' + '  '.join('%10.2f' % (np.nanstd(M[:, q], ddof=1) / (1e6 * sig[q])) for q in range(len(wins))))
    out['flares'] = {'cols': ['day', 'ed_s', 'peak_pct', 'turn', 'swing_pct'] + [wn[0] for wn in wins], 'rows': rows, 'noise_ppm': [round(1e6 * s) for s in sig], 'mean': [round(float(x)) for x in mean], 'se': [round(float(x)) for x in se]}
    # by where the flare falls in the turn: what a patch on the spotted side predicts
    for name, m in (('spotted side coming into view (turn < 0)', ph < 0), ('spotted side going out of view (turn > 0)', ph >= 0)):
        if m.sum() > 1:
            print('   %-44s %2d flares: ' % (name, m.sum()) + '  '.join('%+6.0f +- %4.0f' % (np.nanmean(M[m, q]), 1e6 * sig[q] / np.sqrt(np.isfinite(M[m, q]).sum())) for q in range(len(wins))))
    out['by_turn'] = {name: {'n': int(m.sum()), 'mean': [None if not m.sum() else round(float(np.nanmean(M[m, q]))) for q in range(len(wins))], 'se': [None if not m.sum() else round(float(1e6 * sig[q] / np.sqrt(max(1, np.isfinite(M[m, q]).sum())))) for q in range(len(wins))]} for name, m in (('coming', ph < 0), ('going', ph >= 0))}
    # what the patch reading predicts for each flare, if the patch is the spotted side: light until it has turned out of view
    tset = np.where(np.abs(ph) <= 0.25, (0.25 - ph) * 24 * P, np.nan)
    print('   if the patch were the spotted side, it would go out of view after: ' + ', '.join('%.1f' % x if np.isfinite(x) else 'hidden' for x in tset[np.argsort(ph)]) + ' hours')

    # ---------------- D. the average against two shapes
    half = [(x, x + 0.5) for x in np.arange(3.0, 12.0, 0.5)]
    prof = np.array([np.nanmean(wmean(R, lag, a1, b1)) for a1, b1 in half]) * 1e6
    perr = np.array([np.nanstd(wmean(Rn, lag, a1, b1)) for a1, b1 in half]) * 1e6 / np.sqrt(len(i))
    mid = np.array([(a1 + b1) / 2 for a1, b1 in half])
    def fit(shape):
        L = np.sum(shape * prof / perr ** 2) / np.sum(shape ** 2 / perr ** 2)
        return float(L), float(np.sum(((prof - L * shape) / perr) ** 2))
    T = 12 * P
    shapes = {'one length for every flare, to 7.5 h': (mid < 7.5).astype(float),
              'lengths spread evenly up to half a turn': np.clip(1 - mid / T, 0, None),
              'lengths spread evenly up to half a turn, flares seen only on the near side': np.clip(1 - mid / T, 0, None),
              'a fade with a half-life of 3 h': 0.5 ** (mid / 3.0), 'a fade with a half-life of 6 h': 0.5 ** (mid / 6.0), 'nothing': np.zeros_like(mid)}
    print('\nD. The average of the %d big flares from 3 to 12 hours in half-hour steps (%d points), against shapes; chi-square, lower is better' % (len(i), len(mid)))
    out['shapes'] = {}
    for name, sh in shapes.items():
        if 'near side' in name:
            continue
        L, c2 = fit(sh) if sh.any() else (0.0, float(np.sum((prof / perr) ** 2)))
        out['shapes'][name] = {'level_ppm': round(L), 'chi2': round(c2, 1)}
        print('   %-48s height %+6.0f ppm, chi-square %6.1f' % (name, L, c2))
    out['profile'] = {'mid_h': [float(x) for x in mid], 'ppm': [round(float(x)) for x in prof], 'err': [round(float(x)) for x in perr]}
    # the same with each shape free to choose its own length (two free numbers each), and the patch on the spotted side with the measured places
    best = lambda fam: min(((fit(sh) + (par,)) for par, sh in fam), key=lambda z: z[1])
    fams = {'a step, any end': [(T1, (mid < T1).astype(float)) for T1 in np.arange(4.0, 12.0, 0.5)],
            'lengths spread evenly up to any limit': [(T1, np.clip(1 - mid / T1, 0, None)) for T1 in np.arange(4.0, 30.5, 0.5)],
            'a fade, any half-life': [(h1, 0.5 ** (mid / h1)) for h1 in np.arange(0.5, 30.5, 0.5)]}
    for name, fam in fams.items():
        L, c2, par = best(fam)
        out['shapes'][name] = {'level_ppm': round(L), 'chi2': round(c2, 1), 'par_h': float(par)}
        print('   %-48s height %+6.0f ppm, chi-square %6.1f, best at %.1f h' % (name, L, c2, par))
    seen = np.isfinite(tset)
    if seen.sum() > 2:
        sh = np.array([np.mean(tset[seen] > x) for x in mid]) * seen.sum() / len(tset)
        L, c2 = fit(sh)
        out['shapes']['patch on the spotted side, measured places'] = {'level_ppm': round(L), 'chi2': round(c2, 1)}
        print('   %-48s height %+6.0f ppm, chi-square %6.1f' % ('patch on the spotted side, at the measured places', L, c2))

    # ---------------- E. does the light come back one turn later?
    Y, grid = fs.binned(S, f)
    pk, sb, eb = fs.to_bins(grid, fl[:, 1]), fs.to_bins(grid, fl[:, 0]), fs.to_bins(grid, fl[:, 2] + 10 / 1440)
    RL, ok, lagL = stack_long(Y, pk[i], sb[i], eb[i], bw)
    pp = rng.integers(0, len(Y), 20000); jj = rng.integers(0, len(i), 20000)
    RLn, okn, _ = stack_long(Y, pp, pp - (pk - sb)[i][jj], pp + (eb - pk)[i][jj], bw)
    T2 = 24 * P
    winsL = [('3-7.5 h (the step)', 3, 7.5), ('7.5-%.1f h (patch behind the star)' % T2, 7.5, T2), ('%.1f-%.1f h (patch back in view)' % (T2, 1.5 * T2), T2, 1.5 * T2), ('%.1f-24 h' % (1.5 * T2), 1.5 * T2, 24.0)]
    print('\nE. The longer record, baseline from the hours before the flare and 24 to 29.5 h after it; %d of %d big flares have the data' % (ok.sum(), len(i)))
    # another flare inside the long record?
    later = [[round(24 * float(fl[q, 1] - fl[x, 1]), 1) for q in range(len(fl)) if 0.05 < fl[q, 1] - fl[x, 1] < 30 / 24 and fl[q, 4] >= np.median(fl[big, 4]) / 3] for x in i[ok]]
    print('   bigger flares that follow within 30 h, hours after each flare: ' + '; '.join(str(x) for x in later if x) + (' none' if not any(later) else ''))
    out['long'] = {}
    for name, a1, b1 in winsL:
        v, vn = wmean(RL, lagL, a1, b1) * 1e6, wmean(RLn, lagL, a1, b1) * 1e6
        s1 = float(np.nanstd(vn)); n = int(np.isfinite(v).sum())
        out['long'][name] = {'mean_ppm': round(float(np.nanmean(v))), 'se_ppm': round(s1 / np.sqrt(max(n, 1))), 'n': n}
        print('   %-36s %+6.0f +- %4.0f ppm (%d flares; noise of one flare %.0f)' % (name, np.nanmean(v), s1 / np.sqrt(max(n, 1)), n, s1))
    hrs = [(x, x + 1) for x in range(-8, 30)]
    lp = [float(np.nanmean(wmean(RL, lagL, a1, b1)) * 1e6) for a1, b1 in hrs]
    ln = [float(np.nanstd(wmean(RLn, lagL, a1, b1)) * 1e6 / np.sqrt(max(1, np.isfinite(wmean(RL, lagL, a1, b1)).sum()))) for a1, b1 in hrs]
    print('   hour by hour (ppm): ' + ' '.join('%+.0f' % x if np.isfinite(x) else 'nan' for x in lp))
    print('   noise per hour:     ' + ' '.join('%.0f' % x for x in ln))
    out['long_hours'] = {'from_h': -8, 'ppm': [None if not np.isfinite(x) else round(x) for x in lp], 'err': [round(x) for x in ln]}
    # the same question with a nearer baseline: through 9 to 14.2 h (a patch would be behind the star) and 24 to 29.5 h
    RM, okm, _ = stack_long(Y, pk[i], sb[i], eb[i], bw, mid=(9.0, 14.2))
    RMn, _, _ = stack_long(Y, pp, pp - (pk - sb)[i][jj], pp + (eb - pk)[i][jj], bw, mid=(9.0, 14.2))
    v, vn = wmean(RM, lagL, T2, 1.5 * T2) * 1e6, wmean(RMn, lagL, T2, 1.5 * T2) * 1e6
    s1, n = float(np.nanstd(vn)), int(np.isfinite(v).sum())
    print('   nearer baseline (9 to 14.2 h and 24 to 29.5 h): %.1f-%.1f h %+6.0f +- %4.0f ppm (%d flares; noise of one flare %.0f; %d random moments)' % (T2, 1.5 * T2, np.nanmean(v), s1 / np.sqrt(max(n, 1)), n, s1, int(np.isfinite(vn).sum())))
    out['long_near'] = {'mean_ppm': round(float(np.nanmean(v))), 'se_ppm': round(s1 / np.sqrt(max(n, 1))), 'n': n, 'each': [None if not np.isfinite(x) else round(float(x)) for x in v]}
    hrsn = [(x, x + 1) for x in range(14, 24)]
    print('   hour by hour from 14 h (ppm): ' + ' '.join('%+.0f' % (np.nanmean(wmean(RM, lagL, a1, b1)) * 1e6) for a1, b1 in hrsn))
    print('   noise per hour:               ' + ' '.join('%.0f' % (np.nanstd(wmean(RMn, lagL, a1, b1)) * 1e6 / np.sqrt(max(1, n))) for a1, b1 in hrsn))
    print(json.dumps(out))


if __name__ == '__main__':
    main()
