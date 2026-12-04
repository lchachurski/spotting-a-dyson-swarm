#!/usr/bin/env python3
"""infrared_vs_visible.py: did a dip eat part of the flare's infrared light? (test 15 of idea 1, the owner's question of 4 December 2026)

    cd flarestack && .venv/bin/python -I extra/infrared_vs_visible.py

The owner's angle: a flare adds infrared light, and a swarm that turns its collectors takes infrared light away. If both
happen in the same hours they can cancel, and the rise that test 15 found would be smaller than the flare alone gives.
The test: for every infrared exposure of a TESS star in the 8 hours after a recorded flare, work out the VISIBLE extra
light of the star at that same moment, and from it the infrared rise that a flare of that size should give. Then compare
with the rise that was seen. A dip that ate light would leave the seen rise BELOW the expected one, more so at 4.6 than
at 3.4 micrometres (a swarm's dip is two to seven times deeper at 4.6).

Visible extra light at the moment of the exposure (percent of the star's light in TESS's band):
  while the flare lasts (to the end the finder gave, plus 10 minutes): the saved peak height A times an exponential fade
     whose total is the saved total light of the flare (equivalent duration ED): A exp(-(t - t_peak) / tau), tau = ED / A.
     The minute-by-minute curve was not kept, so this part is a MODEL.
  after the flare's end: the saved 10-minute curve of that flare (the mean of the bins within half an hour of the
     exposure), which holds the afterglow. MEASURED. (The long-window curve where the flare has one; the short-window
     curve only up to 4 hours, because its baseline is fixed on the hours after that.)
Infrared rise expected from it: the flare as a blackbody in front of a star that is a blackbody at its catalogue
temperature. Three flare temperatures: 10,000 K (what flares show in visible light at their peak), 6,000 K, and 5,300 K
(the upper bound that JWST found for the near-infrared light of four flares of TRAPPIST-1: Howard and others 2023, arXiv
2310.03792). The cooler the flare's light, the larger its infrared share: the choice changes the expected rise threefold. A patch that adds V percent
in TESS's band (0.6 to 1.0 micrometres) adds q V percent at an infrared wavelength, with
     q = [B_ir(T_flare) / B_ir(T_star)] / [B_vis(T_flare) / B_vis(T_star)].
Star temperatures: the two flare catalogues (data_catalogs/yang_2023, seli_2025); 3,500 K where neither has one.
A saved curve that is off by more than -2% or +20% is left out as unreliable (faint stars, large variables: 9 exposures).
Also printed: the exposures sorted by the visible rise at their moment (a dip would show most where the flare's light is
weakest), and by the size of the flare (a flare's own glow grows with the flare, a swarm's dip does not).

Everything else as in infrared_flares.py (cuts, visits, windows, baseline, weights, exposures more than 5 sigma off left
out, bootstrap over stars). Blackbodies are a rough model of a flare in the infrared: read the ratio seen / expected as
good to a factor of a few, and the comparison of the two infrared bands as the sharper part.
Written on 4 December 2026.
"""
import csv, json, os, sys, time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import infrared_flares as F                       # the functions of the main analysis (this project's own file)

HERE, ALL, POS = F.HERE, F.ALL, F.POS
RNG = np.random.default_rng(16)
NBOOT = 2000
TFL = (10000.0, 6000.0, 5300.0)
LAMV = np.linspace(0.6, 1.0, 41)
WINS = (('0 to 1 h', (1,)), ('1 to 4 h', (2,)), ('4 to 8 h', (3,)), ('0 to 4 h', (1, 2)), ('0 to 8 h', (1, 2, 3)))


def planck(lam_um, T):
    return lam_um ** -5.0 / np.expm1(14387.77 / (lam_um * T))


def q_ratio(lam_ir, tflare, tstar):
    return (planck(lam_ir, tflare) / planck(lam_ir, tstar)) / (np.mean(planck(LAMV, tflare)) / np.mean(planck(LAMV, tstar)))


def temperatures():
    teff = {}
    p = os.path.join(HERE, 'data_catalogs', 'yang_2023', 'stars.tsv')
    if os.path.exists(p):
        for l in open(p):
            c = l.rstrip('\n').split('\t')
            try:
                teff[int(c[0])] = float(c[1])
            except (ValueError, IndexError):
                pass
    p = os.path.join(HERE, 'data_catalogs', 'seli_2025', 'Table2_flaring_star_catalog.csv')
    if os.path.exists(p):
        for r in csv.DictReader(open(p, newline='', encoding='utf-8', errors='replace')):
            try:
                teff.setdefault(int(r['TIC']), float(r['Teff']))
            except (ValueError, KeyError, TypeError):
                pass
    return {k: v for k, v in teff.items() if np.isfinite(v) and 2000 < v < 12000}


def flare_table(path, zero):
    """Per flare peak (rounded as in the main analysis): which saved list it is in, its row there, and the list's arrays."""
    z = np.load(path); lists = {}
    for w in ('long', 'short'):
        if w + '_tpeak' in z.files:
            lists[w] = {a: z['%s_%s' % (w, a)] for a in ('tpeak', 'tstart', 'tend', 'amp', 'ed_s', 'resid')}
    where = {}
    for w in ('short', 'long'):                   # the long list wins where a flare is in both
        if w in lists:
            for i, tpk in enumerate(np.round(lists[w]['tpeak'], 4)):
                where[float(tpk)] = (w, i)
    keys = np.array(sorted(where))
    return keys + zero, [where[float(x)] for x in keys], lists


def visible(dt_h, which, i, lists):
    """Visible extra light (percent) at dt hours from the peak of one flare, and how it was got ('model', 'curve' or '')."""
    L = lists[which]; A = float(L['amp'][i]); ed = float(L['ed_s'][i])
    tend_h = (float(L['tend'][i]) - float(L['tpeak'][i])) * 24.0
    tau_h = max(ed / max(A, 1e-6) / 3600.0, 1.0 / 60.0)
    model = 100.0 * A * np.exp(-max(dt_h, 0.0) / tau_h) if dt_h >= 0 else 0.0
    if 0 <= dt_h <= tend_h + 1.0 / 6.0:
        return model, 'model'
    pre, last = (8.0, 12.0) if which == 'long' else (4.0, 4.0)
    if dt_h > last:
        return np.nan, ''
    k = int(round((dt_h + pre) * 6.0)); row = L['resid'][i]
    if k + 3 < 0 or k - 3 >= len(row):
        return np.nan, ''                         # outside the saved curve
    seg = row[max(k - 3, 0):min(k + 4, len(row))]; seg = seg[np.isfinite(seg)]
    if len(seg) == 0:
        return np.nan, ''
    return 100.0 * float(seg.mean()) + model, 'curve'


def main():
    t00 = time.time()
    d = np.load(os.path.join(ALL, 'exposures.npz')); D = {a: d[a] for a in d.files}
    stars = {int(r['k']): r for r in csv.DictReader(open(os.path.join(POS, 'positions.csv')))}
    teff = temperatures()
    k, t, table = D['k'], D['bmjd'], D['table']
    moon = D['moon'].view('S1').reshape(-1, 4); cc = D['cc'].view('S1').reshape(-1, 4)
    pcB = F.pieces(k, t, table, 20.0)
    print('q = infrared rise per unit of visible rise, for a blackbody flare in front of a blackbody star (TESS band 0.6 to 1.0 micrometres):')
    for ts_ in (3000.0, 3500.0, 4000.0, 5000.0):
        print('   star of %4d K: ' % ts_ + '; '.join('flare %5d K: %.3f at 3.4, %.3f at 4.6' % (tf, q_ratio(3.4, tf, ts_), q_ratio(4.6, tf, ts_)) for tf in TFL))
    print('   the middle star of the sample (3,445 K): ' + '; '.join('flare %d K: %.2f at 3.4, %.2f at 4.6' % (tf, q_ratio(3.4, tf, 3445.0), q_ratio(4.6, tf, 3445.0)) for tf in (10000, 8000, 7000, 6000, 5300, 4500, 4000, 3600)))
    res = {}; paper = {}
    for name, mk, ek, j in F.BANDS[:2]:
        lam = float(name)
        g = np.isfinite(D[mk]) & np.isfinite(D[ek]) & (D[ek] > 0) & (D['qual'] > 0) & (D['saa'] > 0) & (moon[:, j] == b'0') & (cc[:, j] == b'0') & (D['nb'] == 1)
        kg, tg, mg, eg, pg = k[g], t[g], D[mk][g].astype(np.float64), D[ek][g].astype(np.float64), pcB[g]
        med, n = F.group_median(pg, mg); resid = F.MAG * (mg - med); resid[n < 5] = np.nan
        edges = np.r_[0, np.flatnonzero(np.diff(kg)) + 1, len(kg)]
        R = {a: [] for a in ('star', 'w', 'r', 'sig', 'v', 'src', 'dt', 'ts', 'ed')}
        nstar = 0; nteff = 0
        for a, b in zip(edges[:-1], edges[1:]):
            kk = int(kg[a]); s = stars[kk]
            if s['mission'] != 'tess':
                continue
            path = os.path.join(HERE, 'out_v3', 'tess_%s.npz' % s['id'])
            if not os.path.exists(path):
                continue
            tp, where, lists = flare_table(path, 56999.5)
            if len(tp) == 0:
                continue
            ts = tg[a:b]; w, fl, dt, r, nb = F.run_star(ts, mg[a:b], pg[a:b], tp)
            rr = resid[a:b]; rr = rr[np.isfinite(rr)]
            sc = 1.4826 * np.median(np.abs(rr - np.median(rr))) if len(rr) >= 20 else np.nan
            sig = np.maximum(np.maximum(F.MAG * eg[a:b], sc if np.isfinite(sc) else 2.0), F.FLOOR)
            use = np.isfinite(r) & (w >= 0) & (w <= 3) & (np.abs(r) <= F.CLIP * sig)
            if not use.any():
                continue
            tstar = teff.get(int(s['id']), np.nan); nteff += int(np.isfinite(tstar))
            for i in np.flatnonzero(use):
                v, src = visible(float(dt[i]), where[int(fl[i])][0], where[int(fl[i])][1], lists)
                R['star'].append(nstar); R['w'].append(int(w[i])); R['r'].append(float(r[i])); R['sig'].append(float(sig[i])); R['v'].append(v); R['src'].append(src)
                R['dt'].append(float(dt[i])); R['ts'].append(tstar if np.isfinite(tstar) else 3500.0)
                R['ed'].append(float(lists[where[int(fl[i])][0]]['ed_s'][where[int(fl[i])][1]]))
            nstar += 1
        A = {a: np.array(v) for a, v in R.items()}
        wild = (A['src'] == 'curve') & ((A['v'] < -2.0) | (A['v'] > 20.0))       # a saved curve that is off by more than a flare can explain (faint stars, large variables)
        ok = np.isfinite(A['v']) & ~wild
        print('\n' + '=' * 140 + '\nTESS stars, %s micrometres: %d stars (catalogue temperature known for %d; middle value %d K); exposures in the windows %d, visible light known for %d (left out as unreliable: %d)'
              % (name, nstar, nteff, np.median(A['ts']), len(ok), int(ok.sum()), int(wild.sum())))
        wt = 1.0 / A['sig'] ** 2; V0 = np.where(ok, A['v'], 0.0)
        Q = {tf: np.array([q_ratio(lam, tf, x) for x in A['ts']]) for tf in TFL}
        cols = [A['r'], V0] + [Q[tf] * V0 for tf in TFL]                             # seen, visible, expected at three flare temperatures

        def star_sums(mask):
            S = np.zeros((nstar, len(cols) + 1))
            np.add.at(S[:, 0], A['star'][mask], wt[mask])
            for c, x in enumerate(cols):
                np.add.at(S[:, c + 1], A['star'][mask], wt[mask] * x[mask])
            return S
        cnt = RNG.multinomial(nstar, np.full(nstar, 1.0 / nstar), size=NBOOT).astype(float); one = np.ones((1, nstar))

        def mean_of(S, C):
            tot = C @ S
            with np.errstate(invalid='ignore', divide='ignore'):
                return tot[:, 1:] / tot[:, [0]]
        Sb_all, Sb_ok = star_sums(A['w'] == 0), star_sums((A['w'] == 0) & ok)       # the window before: all its exposures for the infrared, those with a visible value for the visible

        def rise(mask):
            """Seen infrared rise, visible rise and expected infrared rises against the window before; value and bootstrap draws."""
            S = star_sums(mask)
            out = []
            for C in (one, cnt):
                m_, mb_all, mb_ok = mean_of(S, C), mean_of(Sb_all, C), mean_of(Sb_ok, C)
                out.append(np.column_stack([m_[:, 0] - mb_all[:, 0], m_[:, 1:] - mb_ok[:, 1:]]))
            return out[0][0], out[1]
        print('   %-9s %9s %6s %6s | %-24s | %-18s | %-36s | %-20s' % ('window', 'exposures', 'model', 'curve', 'visible rise: mean, median', 'infrared rise seen', 'expected: flare 10,000 (6,000; 5,300) K', 'seen / expected (10,000 K)'))
        for wn, ws in WINS:
            m = np.isin(A['w'], ws) & ok; val, bo = rise(m)
            seen, vis, e10, e6, e20 = val; ratio = bo[:, 0] / bo[:, 2]
            res[(name, wn)] = (seen, np.nanstd(bo[:, 0]), e10, e6, e20)
            paper.setdefault(name, dict(windows=[], bins=[]))['windows'].append(dict(window=wn, exposures=int(m.sum()), visible=float(vis), visible_err=float(np.nanstd(bo[:, 1])),
                                                                                     seen=float(seen), seen_err=float(np.nanstd(bo[:, 0])), expected=[float(e10), float(e6), float(e20)]))
            print('   %-9s %9d %6d %6d | %+6.2f +- %4.2f%%, %+5.2f%%   | %+6.2f +- %4.2f%%   | %+6.2f +- %4.2f%% (%+.2f; %+.2f)             | %s'
                  % (wn, int(m.sum()), int((m & (A['src'] == 'model')).sum()), int((m & (A['src'] == 'curve')).sum()), vis, np.nanstd(bo[:, 1]), np.median(A['v'][m]), seen, np.nanstd(bo[:, 0]),
                     e10, np.nanstd(bo[:, 2]), e6, e20, ('%.1f (%.1f to %.1f)' % (seen / e10, np.nanpercentile(ratio, 16), np.nanpercentile(ratio, 84))) if e10 > 0.1 else 'expected too small'))
        # by how much visible light there was at the moment of the exposure (exposures 0 to 4 hours after the peak)
        m4 = np.isin(A['w'], (1, 2)) & ok
        vq = np.percentile(A['v'][(A['w'] == 1) & ok], (25, 50, 75, 90, 100))
        print('   visible rise at the moment of the exposures of the first hour: a quarter below %.2f%%, half below %.2f%%, three quarters below %.2f%%, nine in ten below %.1f%%, largest %.0f%%' % tuple(vq))
        print('   exposures 0 to 4 hours after the peak, by the visible rise at that moment:')
        print('      %-14s %9s %6s | %-12s | %-18s | %-36s | %s' % ('visible rise', 'exposures', 'stars', 'visible rise', 'infrared rise seen', 'expected: 10,000 K (6,000 K; 5,300 K)', 'seen / visible'))
        for lo, hi in ((-1e9, 0.5), (0.5, 2.0), (2.0, 10.0), (10.0, 1e9)):
            mb = m4 & (A['v'] >= lo) & (A['v'] < hi)
            if mb.sum() < 3:
                continue
            val, bo = rise(mb)
            lab = 'below 0.5%' if lo < 0 else 'above 10%' if hi > 1e8 else '%g to %g%%' % (lo, hi)
            res[(name, 'v ' + lab)] = (val[0], np.nanstd(bo[:, 0]), val[2], val[3], val[4])
            paper[name]['bins'].append(dict(label=lab, exposures=int(mb.sum()), stars=int(len(np.unique(A['star'][mb]))), visible=float(val[1]), seen=float(val[0]), seen_err=float(np.nanstd(bo[:, 0])),
                                            expected=[float(val[2]), float(val[3]), float(val[4])]))
            print('      %-14s %9d %6d | %+7.2f%%     | %+6.2f +- %4.2f%%   | %+6.2f%% (%+.2f%%; %+.2f%%)              | %s'
                  % (lab, int(mb.sum()), len(np.unique(A['star'][mb])), val[1], val[0], np.nanstd(bo[:, 0]), val[2], val[3], val[4], ('%.2f' % (val[0] / val[1])) if val[1] > 0.4 else 'visible rise too small to compare'))
        # by the size of the flare: a flare's own glow grows with the flare, a swarm's dip does not (the idea's second sign)
        print('   by the size of the flare (its total visible light, as seconds of the star\'s own light), exposures 1 to 4 and 4 to 8 hours after the peak:')
        for wn, wsel in (('1 to 4 h', 2), ('4 to 8 h', 3)):
            mw = A['w'] == wsel; cut = np.percentile(A['ed'][mw], (33.3, 66.7)); cells = []
            for lab, mm in (('small', A['ed'] < cut[0]), ('middle', (A['ed'] >= cut[0]) & (A['ed'] < cut[1])), ('large', A['ed'] >= cut[1])):
                val, bo = rise(mw & mm)
                res[(name, wn + ' ' + lab)] = (val[0], np.nanstd(bo[:, 0]))
                cells.append('%s flares (middle size %.0f s; %d exposures): %+.2f +- %.2f%%' % (lab, np.median(A['ed'][mw & mm]), int((mw & mm).sum()), val[0], np.nanstd(bo[:, 0])))
            print('      %s: %s' % (wn, ' | '.join(cells)))
    # the two bands against each other: a dip eats more at 4.6
    print('\n' + '=' * 140 + '\nSEEN MINUS EXPECTED, both bands (a flare is about 1.1 times stronger at 3.4 than at 4.6 whatever its temperature; a dip is 2 to 7 times deeper at 4.6; minus = light missing)')
    for wn in [x[0] for x in WINS] + ['v below 0.5%', 'v 0.5 to 2%', 'v 2 to 10%', 'v above 10%']:
        if ('3.4', wn) not in res or ('4.6', wn) not in res:
            continue
        a3, a4 = res[('3.4', wn)], res[('4.6', wn)]
        print('   %-18s seen %+.2f +- %.2f%% at 3.4 and %+.2f +- %.2f%% at 4.6 | seen minus expected, flare of 10,000 K: %+.2f%% and %+.2f%% | of 6,000 K: %+.2f%% and %+.2f%% | of 5,300 K: %+.2f%% and %+.2f%%'
              % (wn.replace('v ', 'visible '), a3[0], a3[1], a4[0], a4[1], a3[0] - a3[2], a4[0] - a4[2], a3[0] - a3[3], a4[0] - a4[3], a3[0] - a3[4], a4[0] - a4[4]))
    paper['flare_temperatures'] = list(TFL); paper['middle_star_K'] = 3445.0
    paper['share_middle_star'] = {str(int(tf)): [float(q_ratio(3.4, tf, 3445.0)), float(q_ratio(4.6, tf, 3445.0))] for tf in (10000, 8000, 7000, 6000, 5300, 4500, 4000, 3600)}
    with open(os.path.join(os.path.dirname(HERE), 'paper', 'infrared_vs_visible.json'), 'w') as f:
        json.dump(paper, f, indent=1)
    print('\ndone in %.0f s' % (time.time() - t00))


if __name__ == '__main__':
    main()
