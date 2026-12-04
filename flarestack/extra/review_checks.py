#!/usr/bin/env python3
"""review_checks.py: checks that the reviewers of the paper asked for, 28 November 2026. Saved records only.

    python extra/review_checks.py            # everything, about 5 minutes
    python extra/review_checks.py seeds      # one part: seeds, halves, own, counts, kic, ends, shapes, timing, turn

  seeds   how much the score of a flagged star moves when only the random draws of its calibration change
  halves  the two halves of each flagged star: where each half's own step ends, and the heights when both halves
          are given the end of the full sample; the raw statistic before calibration
  own     how many stars score above every one of their own made-up fades (if the made-up fades were a true
          picture of each star, about 1 in 401 would)
  counts  stars that meet checks 2 to 5 at lower thresholds, real search against made-up searches
  kic     KIC 6219880: the hours after its step, after the larger and the smaller flares
  ends    TIC 176980970: where the false steps of its made-up fades end
  shapes  TIC 176980970: the average of its 14 flares against a step, a fade, a swing at the star's turn, nothing
  timing  TIC 176980970: the 14 flares one by one, the same level in each against bumps at different times
  turn    TIC 176980970: light that turns with the star (a different length after each flare) against a step
"""
import csv, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flarestack as fs, afterglow as ag
import luck_check as lc
FS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STARS = [('tess', 'out_v3', '176980970', 'out_v3/left_out.txt'), ('tess', 'out_v3', '420113351', 'out_v3/left_out.txt'),
         ('kepler', 'out_kepler', '6219880', 'out_kepler/hot_stars.txt'), ('kepler', 'out_kepler', '6290811', 'out_kepler/hot_stars.txt')]


def thr_of(d, skipfile):
    skip = {l.split()[0] for l in open(os.path.join(FS, skipfile)) if l.strip() and not l.startswith('#')}
    return lc.threshold(os.path.join(FS, d), skip)


def load(mission, d, sid):
    return ag.load(os.path.join(FS, d, '%s_%s.npz' % (mission, sid)))


def seeds(n=60):
    print('== seeds: the same stars and flares, %d other sets of random draws for the calibration; thresholds unchanged' % n)
    for mission, d, sid, skipfile in STARS:
        thr, _ = thr_of(d, skipfile)
        z, meta, rec = load(mission, d, sid)
        row0, _ = ag.search(z, meta, rec, ag.star_rng(meta))
        w = 'long'
        zs, flagged = [], 0
        for k in range(n):
            row, groups = ag.search(z, meta, rec, np.random.default_rng([1000 + k, int(sid)]))
            zs.append(row['z_' + w])
            flagged += lc.verdict_of(row, w, thr, len(groups[w]) == 5) == 'candidate'
        zs = np.array(zs)
        print('  %s %s: published score %.2f (threshold %.2f); over %d seeds %.2f +- %.2f, from %.2f to %.2f; passes all five checks in %d%%'
              % (mission, sid, row0['z_' + w], thr, n, zs.mean(), zs.std(ddof=1), zs.min(), zs.max(), round(100 * flagged / n)))


def halves():
    print('== halves: each half with its own end (as the search does), and with the end of the full sample')
    for mission, d, sid, skipfile in STARS:
        z, meta, rec = load(mission, d, sid)
        row, groups = ag.search(z, meta, rec, ag.star_rng(meta))
        w = 'long'
        g = groups[w]
        full = g[0]
        s_raw, end_full, tau_full, _ = full.fit(full.b_obs, full.yy)
        ed = z[w + '_ed_s']
        big = ed > np.median(ed)
        print('  %s %s: raw statistic s = %.2f on %d data points (score z = %.2f; calibration mean %.2f, spread used %.2f); full sample: %.0f ppm until %.1f h; median energy of the larger half / smaller half = %.2f'
              % (mission, sid, s_raw, full.dof + 4, row['z_' + w], full.norm[0], full.norm[1], 1e6 * tau_full / full.rec, end_full, np.median(ed[big]) / np.median(ed[~big])))
        hfix = int(np.argmin(np.abs(full.cfg['ends'] - end_full)))
        out = []
        for name, hg in zip(('smaller', 'larger', 'earlier', 'later'), g[1:]):
            b, yy = hg.rhs(hg.y), hg.sumsq(hg.y)
            s, end, tau, _ = hg.fit(b, yy)
            g4, b4 = ag.nnls_grid(hg.G, b)
            q, l = np.unravel_index(int(np.argmax(g4[:, :, hfix])), g4.shape[:2])
            out.append((name, 1e6 * tau / hg.rec, end, 1e6 * b4[q, l, hfix, 3] / hg.rec))
        for a, b_ in ((0, 1), (2, 3)):
            r_free = out[a][1] / out[b_][1] if out[b_][1] > 0 else np.inf
            r_fix = out[a][3] / out[b_][3] if out[b_][3] > 0 else np.inf
            print('     %-7s %5.0f ppm until %4.1f h | %-6s %5.0f ppm until %4.1f h | ratio %.2f. With the end at %.1f h for both: %.0f and %.0f ppm, ratio %.2f (allowed: 0.5 to 2)'
                  % (out[a][0], out[a][1], out[a][2], out[b_][0], out[b_][1], out[b_][2], r_free, end_full, out[a][3], out[b_][3], r_fix))


def own():
    print('== own: stars that score above every one of their own 400 made-up fades (expected by chance: number of stars / 401)')
    for tag, d in (('tess', 'out_v3'), ('kepler', 'out_kepler')):
        dz = np.load(os.path.join(FS, 'out_luck', '%s_jitter0.25_scatter0.npz' % tag))
        Z, sid = dz['z'], [str(x) for x in dz['ids']]
        rows = {r['id']: r for r in csv.DictReader(open(os.path.join(FS, d, 'stage2.csv')))}
        for j, w in enumerate(('short', 'long')):
            n = above = 0
            dev = {}
            for i, s in enumerate(sid):
                r = rows.get(s)
                if r is None or not r.get('n_' + w) or int(r['n_' + w]) < 12 or not np.isfinite(Z[i, j]).all():
                    continue
                n += 1
                zr = float(r['z_' + w])
                above += zr > Z[i, j].max()
                dev[s] = (zr - Z[i, j].mean()) / max(Z[i, j].std(), 1e-6)
            print('  %s %s window: %d testable stars; %d above all their own made-up fades (expected %.1f)' % (tag, w, n, above, n / 401))
            for s in ('176980970', '6219880'):
                if s in dev and w == 'long':
                    print('     %s lies %.1f spreads above the mean of its own made-up fades; %d stars lie further above theirs' % (s, dev[s], sum(1 for v in dev.values() if v > dev[s])))


def counts():
    print('== counts: stars that meet checks 2 to 5 (level, rotation, both splits) at a given score; real search, and the mean of 400 made-up searches')
    for tag, d in (('tess', 'out_v3'), ('kepler', 'out_kepler')):
        rows = list(csv.DictReader(open(os.path.join(FS, d, 'stage2.csv'))))
        dz = np.load(os.path.join(FS, 'out_luck', '%s_jitter0.25_scatter0.npz' % tag))
        Z, F = dz['z'], dz['flags']
        ok = np.isfinite(Z) & (F == lc.ALL)
        for T in (5.0, 5.5, 6.0, 6.5, 7.0):
            real = 0
            for r in rows:
                hit = False
                for w in ('short', 'long'):
                    if not r.get('z_' + w) or float(r['z_' + w]) < T or not r.get('same_every_time_' + w):
                        continue
                    lev = float(r['level_' + w]) if r.get('level_' + w) else np.nan
                    rot = float(r['rot_h']) if r.get('rot_h') else None
                    v = ag.verdict(float(r['z_' + w]), float(r['end_%s_h' % w]), lev, rot, T)
                    hit |= v == 'ok' and r['same_every_time_' + w] == 'yes' and r['repeatable_' + w] == 'yes'
                real += hit
            sim = ((Z >= T) & ok).any(1).sum(0).mean()
            print('  %s, score at least %.1f: real %d, made-up %.1f' % (tag, T, real, sim))
        for T in (5.5, 6.0, 7.0):
            print('  %s: stars meeting all checks per made-up search if the threshold were %.1f: %.2f' % (tag, T, ((Z >= T) & ok).any(1).sum(0).mean()))


def kic():
    from scipy.stats import spearmanr
    print('== kic: KIC 6219880, the hours after its step (5.2 to 8.6 h after the peak), and the hours of the step (1 to 5.2 h)')
    z, meta, rec = load('kepler', 'out_kepler', '6219880')
    w = 'long'
    t = fs.lags(fs.WINDOWS[w])
    R, N = z[w + '_resid'].astype(float), fs.unpack(z[w + '_null'])
    ed, amp, dur = z[w + '_ed_s'], z[w + '_amp'], 24 * (z[w + '_tend'] - z[w + '_tstart'])
    for a, b in ((5.2, 8.6), (1.0, 5.2)):
        sel = (t > a) & (t <= b)
        e = np.array([np.nanmean(x[sel]) if np.isfinite(x[sel]).any() else np.nan for x in R]) * 1e6
        nn = np.array([np.nanmean(x[sel]) for x in N if np.isfinite(x[sel]).mean() > 0.6]) * 1e6
        s1 = np.std(nn)
        big = ed >= np.median(ed)
        okb, oks = big & np.isfinite(e), ~big & np.isfinite(e)
        print('  %.1f to %.1f h: after the %d larger flares %+.0f +- %.0f ppm, after the %d smaller %+.0f +- %.0f ppm (errors from flare-free stacks: one flare %.0f ppm); difference %.1f sigma'
              % (a, b, okb.sum(), e[okb].mean(), s1 / np.sqrt(okb.sum()), oks.sum(), e[oks].mean(), s1 / np.sqrt(oks.sum()), s1,
                 (e[okb].mean() - e[oks].mean()) / (s1 * np.sqrt(1 / okb.sum() + 1 / oks.sum()))))
        m = np.isfinite(e)
        for lab, x in (('energy', ed), ('duration', dur), ('height', amp)):
            rho, p = spearmanr(x[m], e[m])
            print('     rank correlation with flare %s: %.2f (chance %.3f)' % (lab, rho, p))


def ends(nsim=20000):
    print('== ends: TIC 176980970, where the false steps of %d made-up fades end (scores of 4.5 and more); half a turn of the star is 7.34 h' % nsim)
    z, meta, rec = load('tess', 'out_v3', '176980970')
    row, out = lc.simulate(z, meta, rec, nsim, 0.25, 0.0, 11)
    zz, fl, en = out['long'][0], out['long'][1], out['long'][2]
    hi = zz >= 4.5
    grid = ag.SETS['long']['ends']
    print('  %d of %d score 4.5 or more' % (hi.sum(), nsim))
    print('  end (h): share  ' + ', '.join('%.1f: %.1f%%' % (g, 100 * np.isclose(en[hi], g).mean()) for g in grid))
    print('  ending at 7.0 or 7.5 h: %.1f%%; at 3.5, 4.0, 7.0 or 7.5 h (a quarter or half turn): %.1f%%' % (100 * (np.isclose(en[hi], 7.0) | np.isclose(en[hi], 7.5)).mean(),
          100 * np.isin(np.round(en[hi], 1), [3.5, 4.0, 7.0, 7.5]).mean()))
    thr, _ = thr_of('out_v3', 'out_v3/left_out.txt')
    c = (zz >= thr) & (fl == lc.ALL)
    print('  of the %d that pass all five checks: ends %s' % (c.sum(), sorted(np.round(en[c], 1).tolist())))


def shapes():
    print('== shapes: TIC 176980970, average of the 14 flares in half-hour points from 3 to 12 h, against four shapes')
    z, meta, rec = load('tess', 'out_v3', '176980970')
    w = 'long'
    t = fs.lags(fs.WINDOWS[w])
    R, N = z[w + '_resid'].astype(float), fs.unpack(z[w + '_null'])
    k = np.rint(t / fs.BW_H).astype(int)
    g = np.floor(k / 3).astype(int)
    tt, y, e = [], [], []
    for gi in np.unique(g):
        sel = g == gi
        per = np.array([np.nanmean(r[sel]) if np.isfinite(r[sel]).any() else np.nan for r in R])
        pn = np.array([np.nanmean(r[sel]) if np.isfinite(r[sel]).any() else np.nan for r in N])
        tt.append(t[sel].mean() + 0.5 * fs.BW_H); y.append(np.nanmean(per)); e.append(np.nanstd(pn) / np.sqrt(np.isfinite(per).sum()))
    tt, y, e = np.array(tt), 1e6 * np.array(y), 1e6 * np.array(e)
    m = (tt > 3.0) & (tt <= 12.0)
    T, Y, E = tt[m], y[m], e[m]
    P = 14.68
    ends_try = np.arange(3.5, 12.01, 0.5)
    halves_try = np.arange(0.3, 20.01, 0.1)

    def fits(Yv):
        """Chi-square of the four shapes for one set of points, with the best step's height and end and the best fade and swing."""
        c2 = lambda model: float((((Yv - model) / E) ** 2).sum())
        st = (np.inf, 0.0, 0.0)
        for end in ends_try:
            s = (T < end).astype(float)
            h = (Yv * s / E ** 2).sum() / (s / E ** 2).sum()
            if h > 0 and c2(h * s) < st[0]:
                st = (c2(h * s), h, end)
        fd = (np.inf, 0.0, 0.0, None)
        for half in halves_try:
            s = 2.0 ** (-(T - 3.0) / half)
            a = (Yv * s / E ** 2).sum() / (s ** 2 / E ** 2).sum()
            if a > 0 and c2(a * s) < fd[0]:
                fd = (c2(a * s), a, half, a * s)
        A = np.vstack([np.sin(2 * np.pi * T / P) / E, np.cos(2 * np.pi * T / P) / E]).T
        co = np.linalg.lstsq(A, Yv / E, rcond=None)[0]
        mod = co[0] * np.sin(2 * np.pi * T / P) + co[1] * np.cos(2 * np.pi * T / P)
        return c2(0), st, fd, (c2(mod), np.hypot(*co), (np.arctan2(co[0], co[1]) / (2 * np.pi) * P) % P, mod)

    none, st, fd, sw = fits(Y)
    best = st
    print('  %d points; nothing: chi-square %.1f' % (len(T), none))
    print('  a step (height and end free): chi-square %.1f, %.0f ppm until %.1f h' % st)
    print('  a fade (strength and half-life free): chi-square %.1f, half-life %.1f h' % (fd[0], fd[2]))
    print('  a swing at the star\'s turn of %.2f h (strength and phase free): chi-square %.1f, strength %.0f ppm, highest %.1f h after the flare' % (P, sw[0], sw[1], sw[2]))
    # how often does noise alone make a true fade, or a true swing, lose to a step by as much as observed?
    rng = np.random.default_rng(5)
    Ng = np.array([[np.nanmean(r[g == gi]) if np.isfinite(r[g == gi]).any() else np.nan for gi in np.unique(g)] for r in N])[:, m] * 1e6
    Ng = Ng[np.isfinite(Ng).all(1)]
    nfl = len(R)
    for lab, truth, obs in (('fade', fd[3], fd[0] - st[0]), ('swing', sw[3], sw[0] - st[0])):
        hits, ntry = 0, 2000
        for _ in range(ntry):
            Yv = truth + Ng[rng.integers(0, len(Ng), nfl)].mean(0)
            n0, s_, f_, w_ = fits(Yv)
            d = (f_[0] if lab == 'fade' else w_[0]) - s_[0]
            hits += d >= obs
        print('  a true %s with the star\'s noise loses to a step by %.1f or more in %d of %d tries' % (lab, obs, hits, ntry))
    for a, b in ((7.5, 12.0), (12.0, 17.0), (17.0, 20.0)):
        sel = (t > a) & (t <= b)
        per = np.array([np.nanmean(r[sel]) if np.isfinite(r[sel]).any() else np.nan for r in R]) * 1e6
        pn = np.array([np.nanmean(r[sel]) for r in N if np.isfinite(r[sel]).mean() > 0.6]) * 1e6
        print('  level at %.1f to %.1f h: %+.0f +- %.0f ppm%s' % (a, b, np.nanmean(per), np.std(pn) / np.sqrt(np.isfinite(per).sum()), '  (inside the stretch that fixes the baseline)' if a >= 12 else ''))
    print('  the step holds %.0f s of the star\'s light from 3 to 7.5 h (%.0f s from the peak); the 14 flares themselves: %.0f to %.0f s, middle %.0f s'
          % (best[1] * 1e-6 * 4.5 * 3600, best[1] * 1e-6 * 7.5 * 3600, z[w + '_ed_s'].min(), z[w + '_ed_s'].max(), np.median(z[w + '_ed_s'])))


def timing(ntry=4000):
    """TIC 176980970: is the extra light the same in every flare, or does it come as shorter bumps at different
    times (batches of a swarm that turn one after another; or later, smaller flares)? Bumps at different times
    make single flares differ from each other, hour by hour, by more than the noise."""
    print('== timing: TIC 176980970, the 14 flares one by one, 3 to 7.5 h after the peak, in three stretches of 1.5 h')
    z, meta, rec = load('tess', 'out_v3', '176980970')
    w = 'long'
    t = fs.lags(fs.WINDOWS[w])
    R, N = z[w + '_resid'].astype(float) * 1e6, fs.unpack(z[w + '_null']) * 1e6
    edges = [(3.0, 4.5), (4.5, 6.0), (6.0, 7.5)]
    cut = lambda X: np.array([[np.nanmean(x[(t > a) & (t <= b)]) for a, b in edges] for x in X])
    E_, Nn = cut(R), cut(N)
    Nn = Nn[np.isfinite(Nn).all(1)]
    sig = Nn.std(0)
    n = len(E_)
    print('  noise of one flare in one stretch: %s ppm; average of the 14 flares: %s ppm' % (np.round(sig).astype(int).tolist(), np.round(E_.mean(0)).astype(int).tolist()))
    for i in np.argsort(z[w + '_ed_s']):
        print('     flare of %4.0f s: %s' % (z[w + '_ed_s'][i], '  '.join('%+6.0f' % v for v in E_[i])))

    def stats(M):
        between = (((M - M.mean(0)) / sig) ** 2).sum()                              # flares differ from each other, stretch by stretch
        within = (((M - M.mean(1, keepdims=True) - (M.mean(0) - M.mean())) / sig) ** 2).sum()   # a flare's light moves between stretches
        return between, within

    obs = stats(E_)
    rng = np.random.default_rng(3)
    prof = E_.mean(0)
    def sim(kind):
        out = []
        for _ in range(ntry):
            M = Nn[rng.integers(0, len(Nn), n)].copy()
            if kind == 'same':
                M += prof
            else:
                dur = float(kind)
                cover = dur / 6.0                        # share of the 1.5 to 7.5 h span that one bump covers
                height = prof.mean() / cover
                for i in range(n):
                    s0 = rng.uniform(1.5, 7.5 - dur)
                    M[i] += [height * max(0.0, min(b, s0 + dur) - max(a, s0)) / (b - a) for a, b in edges]
            out.append(stats(M))
        return np.array(out)
    print('  measured: flares differ from each other %.1f; light moves between stretches inside a flare %.1f' % obs)
    for kind, lab in (('same', 'the same level in every flare'), ('3', 'one bump of 3 h per flare at a random time'), ('1.5', 'one bump of 1.5 h per flare at a random time')):
        S = sim(kind)
        print('  if %s: %.1f +- %.1f and %.1f +- %.1f; as large as measured or larger in %.1f%% and %.1f%% of tries; as small or smaller in %.1f%% and %.1f%%'
              % (lab, S[:, 0].mean(), S[:, 0].std(), S[:, 1].mean(), S[:, 1].std(), 100 * (S[:, 0] >= obs[0]).mean(), 100 * (S[:, 1] >= obs[1]).mean(),
                 100 * (S[:, 0] <= obs[0]).mean(), 100 * (S[:, 1] <= obs[1]).mean()))

# TIC 176980970: where in the star's turn each of the 14 big flares fell, measured from the light curves in test 11
# (half_turn.py; section 5.3 of the note). Day of the flare (BTJD) and the hours a patch on the most spotted side
# would stay in view after it; None = that side was hidden at the flare.
IN_VIEW = {1551.51: None, 3697.92: None, 1445.23: 7.0, 2133.07: 6.2, 1588.38: 6.1, 2297.58: 4.9, 1665.50: 4.4, 3740.93: 4.2,
           1672.85: 4.1, 2979.86: 3.3, 3046.55: 1.7, 2120.43: 1.6, 3737.41: 1.1, 3022.32: None}


def turn(ntry=4000):
    """TIC 176980970: the owner's objection of 28 November. A patch or a cloud that turns with the star stays in
    view for a time that depends on where in the turn the flare fell. Its light should then last a different time
    after each flare, and the average of many flares should slope down to nothing at half a turn. How often would
    such light pass for the level step that the 14 flares show? Saved record only; the places are those of test 11."""
    print('== turn: TIC 176980970, light that turns with the star (a different length after each flare) against a step of one length')
    z, meta, rec = load('tess', 'out_v3', '176980970')
    w, HALF = 'long', 7.34
    t = fs.lags(fs.WINDOWS[w])
    R, N = z[w + '_resid'].astype(float), fs.unpack(z[w + '_null'])
    g = np.floor(np.rint(t / fs.BW_H).astype(int) / 3).astype(int)
    ug = np.unique(g)
    grp = lambda X: np.array([[np.nanmean(r[g == gi]) if np.isfinite(r[g == gi]).any() else np.nan for gi in ug] for r in X]) * 1e6
    tt = np.array([t[g == gi].mean() + 0.5 * fs.BW_H for gi in ug])
    m = (tt > 3.0) & (tt <= 12.0)
    Rg, Ng = grp(R)[:, m], grp(N)[:, m]
    T, Y, E = tt[m], np.nanmean(Rg, axis=0), np.nanstd(Ng, axis=0) / np.sqrt(np.isfinite(Rg).sum(0))
    Ng = Ng[np.isfinite(Ng).all(1)]
    nfl = len(R)
    c2 = lambda Yv, model: float((((Yv - model) / E) ** 2).sum())
    amp = lambda Yv, sh: max(0.0, float((Yv * sh / E ** 2).sum() / (sh ** 2 / E ** 2).sum()))

    def step(Yv):
        best = (c2(Yv, 0), 0.0, 0.0, np.zeros_like(T))
        for end in np.arange(3.5, 12.01, 0.5):
            sh = (T < end).astype(float); h = amp(Yv, sh)
            if c2(Yv, h * sh) < best[0]:
                best = (c2(Yv, h * sh), h, end, h * sh)
        return best

    def family(Yv, fam):
        best = (np.inf, None, None)
        for par, sh in fam:
            a = amp(Yv, sh)
            if c2(Yv, a * sh) < best[0]:
                best = (c2(Yv, a * sh), a * sh, par)
        return best

    seen = np.array([v for v in IN_VIEW.values() if v is not None])
    fams = [('a cloud anywhere around the star: lengths spread evenly up to half a turn', [(HALF, np.clip(1 - T / HALF, 0, None))]),
            ('a patch anywhere on the surface, seen at a slant near the edge', [(HALF, np.where(T < HALF, (1 + np.cos(np.pi * T / HALF)) / 2, 0.0))]),
            ('lengths spread evenly up to any limit', [(L, np.clip(1 - T / L, 0, None)) for L in np.arange(3.5, 30.01, 0.5)]),
            ('a patch on the spotted side, at the places measured in test 11', [(0, np.array([(seen > x).sum() for x in T]) / len(IN_VIEW))])]
    st = step(Y)
    print('  %d points from 3 to 12 h; nothing: chi-square %.1f; a step (height and end free): %.1f, %.0f ppm until %.1f h' % (len(T), c2(Y, 0), st[0], st[1], st[2]))
    rng = np.random.default_rng(7)
    noise = lambda: Ng[rng.integers(0, len(Ng), nfl)].mean(0)
    for name, fam in fams:
        c, model, par = family(Y, fam)
        obs = c - st[0]
        lose = sum((family(Yv, fam)[0] - step(Yv)[0]) >= obs for Yv in (model + noise() for _ in range(ntry)))
        d_step = np.array([family(Yv, fam)[0] - step(Yv)[0] for Yv in (st[3] + noise() for _ in range(ntry))])
        print('  %s:\n     chi-square %.1f%s; worse than the step by %.1f. If this shape were the truth, noise would make it lose by that much in %d of %d tries (%.2f%%).'
              ' If the step were the truth: by that much or more in %.0f%% of tries (middle value %.1f)'
              % (name, c, '' if len(fam) == 1 else ' (best limit %.1f h)' % par, obs, lose, ntry, 100 * lose / ntry, 100 * (d_step >= obs).mean(), np.median(d_step)))

    # flare by flare, with the places of test 11
    day = np.round(z[w + '_tpeak'], 2)
    keys = np.array(sorted(IN_VIEW))
    view = [IN_VIEW[float(keys[np.argmin(np.abs(keys - d))])] if np.abs(keys - d).min() < 0.03 else 'unknown' for d in day]
    if 'unknown' in view:
        print('  flare days in the record do not match the table of test 11: %s' % day.tolist()); return
    win = lambda X, a, b: np.array([np.nanmean(x[(t > a) & (t <= b)]) if np.isfinite(x[(t > a) & (t <= b)]).mean() > 0.4 else np.nan for x in X]) * 1e6
    for a, b in ((5.25, 7.5), (3.0, 7.5)):
        v, sig = win(R, a, b), float(np.nanstd(win(N, a, b)))
        if (a, b) == (5.25, 7.5):
            for lab, sel in (('patch gone before 5.25 h', [x is not None and x < 5.25 for x in view]), ('patch in view past 5.25 h', [x is not None and x >= 5.25 for x in view]),
                             ('spotted side hidden at the flare', [x is None for x in view])):
                sel = np.array(sel) & np.isfinite(v)
                print('  %.2f to %.1f h, %-32s %d flares: %+6.0f +- %.0f ppm (%.1f sigma)' % (a, b, lab + ':', sel.sum(), v[sel].mean(), sig / np.sqrt(sel.sum()), v[sel].mean() / (sig / np.sqrt(sel.sum()))))
        else:
            share = np.array([0.0 if x is None else float(np.clip(x - a, 0, b - a) / (b - a)) for x in view])     # share of the stretch in which the patch is in view
            ok = np.isfinite(v)
            same = float((((v[ok] - v[ok].mean()) / sig) ** 2).sum())
            h = max(0.0, float((v[ok] * share[ok]).sum() / (share[ok] ** 2).sum()))
            patch = float((((v[ok] - h * share[ok]) / sig) ** 2).sum())
            print('  %.1f to %.1f h, the %d flares one by one (noise of one flare %.0f ppm): the same level in each: chi-square %.1f; light only while a patch on the spotted side is in view: %.1f (height %.0f ppm); nothing: %.1f'
                  % (a, b, ok.sum(), sig, same, patch, h, float(((v[ok] / sig) ** 2).sum())))
            from scipy.stats import spearmanr
            rho, pv = spearmanr(share[ok], v[ok])
            print('     rank correlation of a flare\'s light with the time its patch is in view: %+.2f (chance %.2f)' % (rho, pv))
            # how often would a true patch on the spotted side look this much like the same level in every flare?
            sims = np.array([(lambda vv: (((vv - vv.mean()) / sig) ** 2).sum() - (((vv - max(0.0, (vv * share[ok]).sum() / (share[ok] ** 2).sum()) * share[ok]) / sig) ** 2).sum())(h * share[ok] + rng.normal(0, sig, ok.sum())) for _ in range(ntry)])
            print('     a true patch of that height would fit the same level better than itself by %.1f or more in %.2f%% of tries' % (patch - same, 100 * (-sims >= patch - same).mean()))


if __name__ == '__main__':
    todo = sys.argv[1:] or ['seeds', 'halves', 'own', 'counts', 'kic', 'ends', 'shapes', 'timing', 'turn']
    for name in todo:
        globals()[name]()
