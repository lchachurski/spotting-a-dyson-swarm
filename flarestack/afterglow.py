#!/usr/bin/env python3
"""Stage 2 of the flare-reflex test. Reads the curves stage 1 saved (out_dir/*.npz) and needs no download.

    python afterglow.py out_v2                 # search every star, write out_v2/stage2.csv
    python afterglow.py out_v2 --show 12345    # one star: numbers and a picture

For each star the curves around its big flares are lined up on the flare peak. The natural fade is
modelled as the sum of
  - the standard flare shape (Davenport 2014), scaled to each flare's own height and length,
  - a slow tail that is stronger after bigger flares,
  - a slow tail that is the same after every flare.
All three decay smoothly. The search asks whether adding one more thing improves the fit: a level
step that is the same after every flare and ends at some time H after the peak.

Four safeguards against being fooled by an ordinary fade. A star is a candidate only if it passes all:
  1. Score. The improvement is compared with what the very same fit finds in curves with no flare in
     them, taken where possible at the same rotation phase of the star as each flare.
  2. Level. The excess over the fitted fade must be about as strong at the start of the step as at its
     end. A late bump (weak, then strong) or a slowly fading shoulder (strong, then weak) fails.
  3. Not tied to the rotation. In fast rotators the active region that flared comes back into view one
     turn later and often brightens again. A step that ends just after a whole number of turns fails.
  4. The same every time. The flares are split into a smaller and a bigger half; the step has to show
     up in both, at a similar size. A natural fade grows with flare size and fails. Stars with fewer
     than 12 usable flares cannot be split and cannot be candidates.
  5. Repeatable. The flares are also split into an earlier and a later half by date. A chance wiggle
     in the average does not show up in both; something really there does.

Fake steps are added to the real curves to find the smallest one that would have passed all five.
"""
import argparse, csv, glob, itertools, json, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import flarestack as fs

QS = np.array([0.5, 0.75, 1.0, 1.5, 2.25, 3.5])                # stretch of the standard flare shape
# tl: decay times tried for the slow tails. ends: trial end times of the step, kept at least an hour inside the test
# window so that the drop itself is always seen. holds: lengths of the fake steps. All in hours after the flare peak.
SETS = {'short': dict(tl=np.array([0.5, 1.0, 1.5, 2.5, 4.0]), ends=np.arange(1.5, 3.01, 0.25), holds=[1.5, 2.0, 2.5, 3.0]),
        'long': dict(tl=np.array([1.0, 2.0, 3.0, 5.0, 8.0]), ends=np.arange(2.5, 10.51, 0.5), holds=[4.0, 6.0, 8.0, 10.0])}
SETTLE = 0.5      # hours after the flare's end that are left out: the standard flare shape fits worst right there
TAUS = np.array([100, 150, 200, 300, 500, 750, 1000, 1500, 2000, 3000, 5000, 7500, 10000, 20000])   # fake step sizes, ppm
HALF_MIN, HALF_Z, HALF_RATIO = 12, 2.0, 2.0       # flares needed to split in two; score each half must reach; allowed size ratio
SD_FLOOR = 0.5                                    # smallest spread of chance-only scores used when turning a fit into a score
LEVEL = (0.5, 2.0)                                # allowed ratio of the excess early in the step to the excess late in it
TURN = (-1.0, 2.0)                                # hours around a whole number of rotations where a step's end is not trusted
# The repaired search of 28 November 2026. Switched on with FLARESTACK_REPAIR=1 in the environment, so that the worker
# processes see it too; without it the search is the published one, number for number. Three repairs, after the review of
# the paper: (1) many more no-flare sets behind each score, so that a score no longer depends on its random draws;
# (2) the two halves of a star are fitted with the end of the full sample, so that "the same step" means the same end;
# (3) a step that ends at a half turn of the star is rejected like one that ends at a whole turn.
REPAIR = os.environ.get('FLARESTACK_REPAIR') == '1'
NNULL_FULL, NNULL_HALF = (200, 120) if REPAIR else (40, 30)
# The flare shape of the fade model: Davenport et al. (2014), unless FLARESTACK_TEMPLATE names one of profiles.py (test 16,
# 7 December 2026: the average profiles of Pietras et al. 2022). Without the switch every number is as before. With it the
# table gets the shape's name, so the published one is not overwritten.
TEMPLATE = os.environ.get('FLARESTACK_TEMPLATE', '')
if TEMPLATE:
    import profiles
    SHAPE, K_AREA = profiles.get(TEMPLATE)
else:
    SHAPE, K_AREA = (lambda x: 0.689 * np.exp(-1.6 * x) + 0.303 * np.exp(-0.2783 * x)), 1.8
TABLE = ('stage2_repaired' if REPAIR else 'stage2') + ('_' + TEMPLATE if TEMPLATE else '') + '.csv'


def nnls_grid(G, b):
    """Least squares with all coefficients >= 0, solved at once for a whole grid of small problems.
    G (..., p, p), b (..., p). Returns the drop in chi-square and the coefficients."""
    p = b.shape[-1]
    best, beta = np.zeros(b.shape[:-1]), np.zeros(b.shape)
    for mask in itertools.product([False, True], repeat=p):
        idx = [i for i in range(p) if mask[i]]
        if not idx:
            continue
        Gs, bs = G[..., idx, :][..., :, idx], b[..., idx]
        Gs = Gs + (1e-10 * np.trace(Gs, axis1=-2, axis2=-1)[..., None, None] + 1e-30) * np.eye(len(idx))
        x = np.linalg.solve(Gs, bs[..., None])[..., 0]
        gain = (bs * x).sum(-1)
        better = (x >= 0).all(-1) & np.isfinite(gain) & (gain > best)
        if better.any():
            best = np.where(better, gain, best)
            row = np.zeros((int(better.sum()), p))
            row[:, idx] = x[better]
            beta[better] = row
    return best, beta


class Star:
    """One star's curves in one window set (optionally only some of its flares), with the heavy sums done once."""

    def __init__(self, z, w, rec, rng, keep=None, nnull=None):
        W, cfg = fs.WINDOWS[w], SETS[w]
        self.w, self.cfg, self.rec, self.rng, self.nnull, self._inj = w, cfg, rec, rng, (NNULL_FULL if nnull is None else nnull), {}
        idx = np.arange(len(z[w + '_resid'])) if keep is None else np.flatnonzero(keep)
        self.t = t = fs.lags(W)
        self.R = z[w + '_resid'][idx].astype(float)
        self.n = n = len(idx)
        N = fs.unpack(z[w + '_null'])
        M = fs.unpack(z[w + '_match'])[idx] if w + '_match' in z.files else np.full((n, 0, N.shape[1]), np.nan)
        self.have = np.isfinite(M).mean(2) > 0.5 if M.shape[1] else np.zeros((n, 0), bool)     # which same-phase curves exist
        self.matched = bool(M.shape[1]) and (self.have.any(1).mean() >= 0.6)
        sig = np.nanstd(N, axis=0)
        for k in range(N.shape[1]):                      # fill gaps in the no-flare curves by resampling that column
            ok = np.isfinite(N[:, k])
            if ok.any():
                N[~ok, k] = rng.choice(N[ok, k], int((~ok).sum()))
                bad = ~np.isfinite(M[:, :, k])
                M[:, :, k][bad] = rng.choice(N[ok, k], int(bad.sum()))
        self.N, self.M = np.nan_to_num(N), np.nan_to_num(M)
        amp, ed = z[w + '_amp'][idx], z[w + '_ed_s'][idx]
        self.S = S = ed / np.median(ed)
        half = np.clip(ed / (K_AREA * amp) / 3600, 0.01, 3.0)                   # each flare's width at half height, hours
        after = 24 * (z[w + '_tend'][idx] - z[w + '_tpeak'][idx]) + SETTLE
        self.t0 = float(np.median(after))               # when the data of a typical flare begin, hours after its peak
        test = np.isfinite(self.R) & (t[None, :] > after[:, None]) & (t[None, :] <= W['wmax'])
        self.dof = max(1, int(test.sum()) - 4)
        sig[~np.isfinite(sig) | (sig <= 0)] = np.nanmedian(sig[sig > 0]) if (sig > 0).any() else 1.0
        self.Wt = Wt = test / sig[None, :] ** 2
        self.y = np.nan_to_num(self.R)
        pos = (t > 0)[None, :]
        tt = np.maximum(t, 0)[None, None, :] / (QS[:, None, None] * half[None, :, None])
        self.C1 = C1 = amp[None, :, None] * SHAPE(tt) * pos[None]
        self.E = E = np.exp(-np.maximum(t, 0)[None, :] / cfg['tl'][:, None]) * pos
        self.ST = ST = ((t[None, :] > 0) & (t[None, :] < cfg['ends'][:, None])).astype(float)
        Q, L, H = len(QS), len(cfg['tl']), len(cfg['ends'])
        G, e = np.zeros((Q, L, H, 4, 4)), np.einsum
        g11, g12, g13, g14 = e('ik,qik,qik->q', Wt, C1, C1), e('ik,qik,i,lk->ql', Wt, C1, S, E), e('ik,qik,lk->ql', Wt, C1, E), e('ik,qik,hk->qh', Wt, C1, ST)
        g22, g23, g33 = e('ik,i,i,lk,lk->l', Wt, S, S, E, E), e('ik,i,lk,lk->l', Wt, S, E, E), e('ik,lk,lk->l', Wt, E, E)
        g24, g34, g44 = e('ik,i,lk,hk->lh', Wt, S, E, ST), e('ik,lk,hk->lh', Wt, E, ST), e('ik,hk,hk->h', Wt, ST, ST)
        G[..., 0, 0] = g11[:, None, None]; G[..., 1, 1] = g22[None, :, None]; G[..., 2, 2] = g33[None, :, None]; G[..., 3, 3] = g44[None, None, :]
        G[..., 0, 1] = G[..., 1, 0] = g12[:, :, None]; G[..., 0, 2] = G[..., 2, 0] = g13[:, :, None]; G[..., 0, 3] = G[..., 3, 0] = g14[:, None, :]
        G[..., 1, 2] = G[..., 2, 1] = g23[None, :, None]; G[..., 1, 3] = G[..., 3, 1] = g24[None, :, :]; G[..., 2, 3] = G[..., 3, 2] = g34[None, :, :]
        self.G = G

    def rhs(self, y):
        e, Q, L, H = np.einsum, len(QS), len(self.cfg['tl']), len(self.cfg['ends'])
        b = np.zeros((Q, L, H, 4))
        b[..., 0] = e('ik,qik,ik->q', self.Wt, self.C1, y)[:, None, None]
        b[..., 1] = e('ik,i,lk,ik->l', self.Wt, self.S, self.E, y)[None, :, None]
        b[..., 2] = e('ik,lk,ik->l', self.Wt, self.E, y)[None, :, None]
        b[..., 3] = e('ik,hk,ik->h', self.Wt, self.ST, y)[None, None, :]
        return b

    def sumsq(self, y):
        return float((self.Wt * y * y).sum())

    def fit(self, b, yy, hfix=None):
        """Best improvement from adding a step, over all trial end times, measured against the scatter the
        fade model leaves behind (so a star whose fade the model fits badly does not score high for that alone).
        With hfix the step's end is not searched for: it is the trial end number hfix.
        Returns (score before calibration, end time, step size, details for plotting)."""
        g3, b3 = nnls_grid(self.G[:, :, 0, :3, :3], b[:, :, 0, :3])
        g4, b4 = nnls_grid(self.G, b)
        best4 = g4.reshape(-1, g4.shape[-1]).max(0)
        f = (best4 - g3.max()) / np.maximum((yy - best4) / self.dof, 1e-12)
        h = int(np.argmax(f)) if hfix is None else int(hfix)
        q, l = np.unravel_index(int(np.argmax(g4[:, :, h])), g4.shape[:2])
        q3, l3 = np.unravel_index(int(np.argmax(g3)), g3.shape)
        return float(np.sqrt(max(f[h], 0))), float(self.cfg['ends'][h]), float(b4[q, l, h, 3]), (q, l, h, b4[q, l, h], q3, l3, b3[q3, l3])

    def stat_all(self, b, yy):
        """The score before calibration for every trial end time at once."""
        g3, _ = nnls_grid(self.G[:, :, 0, :3, :3], b[:, :, 0, :3])
        g4, _ = nnls_grid(self.G, b)
        best4 = g4.reshape(-1, g4.shape[-1]).max(0)
        return np.sqrt(np.maximum((best4 - g3.max()) / np.maximum((yy - best4) / self.dof, 1e-12), 0))

    def level(self, y, det):
        """Excess over the fitted fade in the first third of the step, divided by the excess in its last third.
        About 1 for a level step. Not a number when the stretch is too short to judge."""
        q, l, h, b4 = det[0], det[1], det[2], det[3]
        fade = b4[0] * self.C1[q] + (b4[1] * self.S[:, None] + b4[2]) * self.E[l][None, :]
        H = float(self.cfg['ends'][h])
        if H - self.t0 < 0.75:
            return np.nan
        e = []
        for a, b in ((self.t0, self.t0 + (H - self.t0) / 3), (H - (H - self.t0) / 3, H)):
            m = self.Wt * ((self.t > a) & (self.t <= b))[None, :]
            e.append(float(((y - fade) * m).sum() / m.sum()) if m.sum() > 0 else np.nan)
        if not np.isfinite(e[0]) or not np.isfinite(e[1]):
            return np.nan
        return e[0] / e[1] if e[1] > 0 else np.inf

    def draw(self):
        """One set of no-flare curves, as many as there are flares. Where possible each comes from the same
        rotation phase as its flare; otherwise from a random moment."""
        d = self.N[self.rng.integers(0, len(self.N), self.n)]
        if self.matched:
            for i in np.flatnonzero(self.have.any(1)):
                d[i] = self.M[i, self.rng.choice(np.flatnonzero(self.have[i]))]
        return d

    def run(self, hfix=None):
        self.b_obs, self.yy = self.rhs(self.y), self.sumsq(self.y)
        s_obs, h_obs, tau_obs, det = self.fit(self.b_obs, self.yy, hfix)
        # Chance-only fits often find no step at all and score exactly 0, so their spread can be tiny.
        # The floor (about the typical spread across stars) keeps a quiet star from turning a small number into a huge score.
        if hfix is None:
            null = np.array([self.fit(self.rhs(d), self.sumsq(d))[0] for d in (self.draw() for _ in range(self.nnull + 1))])
            self.norm = (null[:-1].mean(), max(null[:-1].std(), SD_FLOOR))
        else:                                # a fixed end: calibrate every trial end, so that fake steps with other ends can be scored too
            allh = np.array([self.stat_all(self.rhs(d), self.sumsq(d)) for d in (self.draw() for _ in range(self.nnull + 1))])
            self.norm_h = (allh[:-1].mean(0), np.maximum(allh[:-1].std(0), SD_FLOOR))
            self.norm = (float(self.norm_h[0][hfix]), float(self.norm_h[1][hfix]))
            null = allh[:, hfix]
        return dict(n=self.n, z=(s_obs - self.norm[0]) / self.norm[1], end_h=h_obs, step_ppm=1e6 * tau_obs / self.rec,
                    z_control=(null[-1] - self.norm[0]) / self.norm[1], matched=self.matched, level=self.level(self.y, det))

    def with_step(self, hold, tau_ppm, hfix=None):
        """Score and fitted step size after adding a fake step of tau_ppm (at the star) lasting `hold` hours."""
        if hold not in self._inj:
            step = np.broadcast_to(((self.t > 0) & (self.t < hold)).astype(float), self.y.shape)
            self._inj[hold] = (self.rhs(step), float((self.Wt * self.y * step).sum()), float((self.Wt * step).sum()))
        v, a1, a2 = self._inj[hold]
        c = 1e-6 * tau_ppm * self.rec
        s, end, tau, det = self.fit(self.b_obs + c * v, self.yy + 2 * c * a1 + c * c * a2, hfix)
        step = ((self.t > 0) & (self.t < hold)).astype(float)[None, :]
        norm = self.norm if hfix is None else (self.norm_h[0][hfix], self.norm_h[1][hfix])
        return (s - norm[0]) / norm[1], tau, end, self.level(self.y + c * step, det)


def halves_agree(zl, tl, zh, th):
    return zl >= HALF_Z and zh >= HALF_Z and tl > 0 and th > 0 and 1 / HALF_RATIO <= tl / th <= HALF_RATIO


def end_index(w, end):
    """Which trial end time of window set w a fitted end is."""
    return int(np.argmin(np.abs(SETS[w]['ends'] - end)))


def tied(end, rot_h):
    """Does the step end where the star's turn alone could end it? Whole turns; in the repaired search half turns too."""
    if not rot_h:
        return False
    marks = [k * rot_h / 2 for k in range(1, 7)] if REPAIR else [k * rot_h for k in (1, 2, 3)]
    return any(m + TURN[0] <= end <= m + TURN[1] for m in marks)


def verdict(z, end, level, rot_h, thr):
    """Checks 1-3 on the fit to all of a star's flares."""
    if z < thr:
        return 'below threshold'
    if not (np.isfinite(level) and LEVEL[0] <= level <= LEVEL[1]):
        return 'not level'
    if tied(end, rot_h):
        return 'tied to rotation'
    return 'ok'


def build(z, w, rec, rng):
    """The star's flares as a whole and, when there are enough of them, split two ways:
    smaller / bigger half by energy, and earlier / later half by date."""
    ed, tp = z[w + '_ed_s'], z[w + '_tpeak']
    group = [Star(z, w, rec, rng)]
    if len(ed) >= HALF_MIN:
        big, late = ed > np.median(ed), tp > np.median(tp)
        group += [Star(z, w, rec, rng, keep=k, nnull=NNULL_HALF) for k in (~big, big, ~late, late)]
    return group


def smallest_found(group, hold, thr, rot_h):
    """Smallest fake step lasting `hold` hours that passes everything a real one must pass (None if none does)."""
    def found(i):
        za, _, end, lev = group[0].with_step(hold, TAUS[i])
        if len(group) == 1 or verdict(za, end, lev, rot_h, thr) != 'ok':
            return False
        hfix = end_index(group[0].w, end) if REPAIR else None
        r = [g.with_step(hold, TAUS[i], hfix) for g in group[1:]]
        return halves_agree(r[0][0], r[0][1], r[1][0], r[1][1]) and halves_agree(r[2][0], r[2][1], r[3][0], r[3][1])
    if not found(len(TAUS) - 1):
        return None
    lo, hi = -1, len(TAUS) - 1                           # bigger steps are easier to find, so bisect
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if found(mid) else (mid, hi)
    return int(TAUS[hi])


def star_rng(meta):
    """Each star gets its own fixed stream of random numbers, so its scores are the same whichever other
    stars are in the run, and the same in the table as under --show."""
    return np.random.default_rng([4, int(meta['id'])])


def load(path):
    z = np.load(path)
    meta = json.load(open(path[:-4] + '.json'))
    bw = meta.get('bw_h', 1 / 6)                      # the star's own bin width: 10 minutes, or the sampling for 30-minute data
    # Stage 1 stored the width rounded to six decimals for a while. With 0.166667 instead of one sixth of an hour, a bin
    # that sits exactly on a boundary can fall on the other side of it, and a score moves by a few hundredths.
    fs.BW_H = 1 / 6 if abs(bw - 1 / 6) < 1e-5 else bw
    rec = {r['win']: r.get('rec', 1.0) for r in meta.get('results', []) if r['cls'] == meta.get('cls')}
    return z, meta, rec


def search(z, meta, rec, rng):
    """All numbers for one star. Returns (row for the csv, the fitted objects per window set)."""
    row = dict(mission=meta['mission'], id=meta['id'], mode=meta['mode'], rot_h=None if not meta.get('rot_period_d') else round(24 * meta['rot_period_d'], 2))
    groups = {}
    for w in SETS:
        if w + '_resid' not in z.files or len(z[w + '_resid']) < 8 or len(z[w + '_null']) < 30:
            continue
        g = groups[w] = build(z, w, rec.get(w, 1.0), rng)
        if REPAIR:                              # the halves get the end that the full sample chose
            r = [g[0].run()]
            r += [s.run(end_index(w, r[0]['end_h'])) for s in g[1:]]
        else:
            r = [s.run() for s in g]
        row.update({'n_' + w: r[0]['n'], 'z_' + w: round(r[0]['z'], 2), 'end_%s_h' % w: r[0]['end_h'], 'step_%s_ppm' % w: round(r[0]['step_ppm']),
                    'zc_' + w: round(r[0]['z_control'], 2), 'same_phase_noise_' + w: 'yes' if r[0]['matched'] else 'no',
                    'level_' + w: None if not np.isfinite(r[0]['level']) else round(float(r[0]['level']), 2)})
        if len(g) == 5:
            row.update({'z_small_' + w: round(r[1]['z'], 2), 'step_small_%s_ppm' % w: round(r[1]['step_ppm']), 'z_big_' + w: round(r[2]['z'], 2),
                        'step_big_%s_ppm' % w: round(r[2]['step_ppm']), 'same_every_time_' + w: 'yes' if halves_agree(r[1]['z'], r[1]['step_ppm'], r[2]['z'], r[2]['step_ppm']) else 'no',
                        'z_early_' + w: round(r[3]['z'], 2), 'step_early_%s_ppm' % w: round(r[3]['step_ppm']), 'z_late_' + w: round(r[4]['z'], 2),
                        'step_late_%s_ppm' % w: round(r[4]['step_ppm']), 'repeatable_' + w: 'yes' if halves_agree(r[3]['z'], r[3]['step_ppm'], r[4]['z'], r[4]['step_ppm']) else 'no'})
    return row, groups


def show(out_dir, ident):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    path = glob.glob(os.path.join(out_dir, '*_%d.npz' % int(ident)))[0]
    z, meta, rec = load(path)
    row, groups = search(z, meta, rec, star_rng(meta))
    fig, axes = plt.subplots(2, 1, figsize=(8, 6))
    for ax, w in zip(axes, SETS):
        if w not in groups:
            continue
        st, W = groups[w][0], fs.WINDOWS[w]
        _, _, _, (q, l, h, b4, q3, l3, b3) = st.fit(st.b_obs, st.yy)
        test = st.Wt > 0
        avg = lambda M: np.array([M[test[:, k], k].mean() if test[:, k].any() else np.nan for k in range(M.shape[1])])
        fade = b3[0] * st.C1[q3] + b3[1] * st.S[:, None] * st.E[l3][None, :] + b3[2] * st.E[l3][None, :]
        both = b4[0] * st.C1[q] + b4[1] * st.S[:, None] * st.E[l][None, :] + b4[2] * st.E[l][None, :] + b4[3] * st.ST[h][None, :]
        print('%s window: %d flares, score %.2f (one chance-only draw: %.2f), best step %s ppm ending %.2f h after the peak' % (w, row['n_' + w], row['z_' + w], row['zc_' + w], row['step_%s_ppm' % w], row['end_%s_h' % w]))
        print('   level (early excess / late excess): %s' % row['level_' + w])
        if 'z_small_' + w in row:
            print('   smaller flares: score %.2f, step %s ppm | bigger flares: score %.2f, step %s ppm | same every time: %s' % (row['z_small_' + w], row['step_small_%s_ppm' % w], row['z_big_' + w], row['step_big_%s_ppm' % w], row['same_every_time_' + w]))
            print('   earlier flares: score %.2f, step %s ppm | later flares: score %.2f, step %s ppm | repeatable: %s' % (row['z_early_' + w], row['step_early_%s_ppm' % w], row['z_late_' + w], row['step_late_%s_ppm' % w], row['repeatable_' + w]))
        print('   hours      data   fade only   fade + step   (ppm, averaged over flares)')
        d, m3, m4, dh = avg(st.y), avg(fade), avg(both), 1.0 if w == 'long' else 0.5
        for a in np.arange(0, W['wmax'], dh):
            k = (st.t > a) & (st.t <= a + dh)
            if np.isfinite(d[k]).any():
                print('   %4.1f-%-4.1f %7.0f %10.0f %12.0f' % (a, a + dh, 1e6 * np.nanmean(d[k]), 1e6 * np.nanmean(m3[k]), 1e6 * np.nanmean(m4[k])))
        ax.plot(st.t, 1e6 * d, color='#eb6834', lw=1.2, label='measured, average of %d flares' % st.n)
        ax.plot(st.t, 1e6 * m3, color='0.35', lw=1, label='natural fade (model)')
        ax.plot(st.t, 1e6 * m4, color='#2a78d6', lw=1, ls='--', label='fade + best step (score %.1f)' % row['z_' + w])
        ax.set_xlim(0, W['wmax']); ax.axhline(0, color='0.6', lw=0.6); ax.set_ylabel('ppm'); ax.legend(fontsize=7, frameon=False)
        ax.set_title('%s %s, %s window' % (meta['mission'], meta['id'], w), fontsize=9, loc='left')
    axes[-1].set_xlabel('hours after the flare peak')
    fig.tight_layout(); fig.savefig(path[:-4] + '_stage2.png', dpi=110)
    print('picture: ' + path[:-4] + '_stage2.png')


def _score(path):
    """First pass, one star: the search itself. Gives the star's row, or nothing if there is nothing to search."""
    try:
        z, meta, rec = load(path)
    except Exception:                    # a file a running batch has not finished writing
        return None
    if meta.get('version') != fs.VERSION:
        return None
    row, groups = search(z, meta, rec, star_rng(meta))
    return row if groups else None


def _limits(job):
    """Second pass, one star, once the threshold is known: its verdicts and the smallest fake steps found again.
    The search is repeated with the star's own random numbers, so it gives exactly the row of the first pass."""
    path, thr = job
    z, meta, rec = load(path)
    row, groups = search(z, meta, rec, star_rng(meta))
    for w, g in groups.items():
        v = verdict(row['z_' + w], row['end_%s_h' % w], row['level_' + w] if row['level_' + w] is not None else np.nan, row['rot_h'], thr)
        if v == 'ok':
            v = ('too few flares' if len(g) == 1 else 'not the same every time' if row['same_every_time_' + w] != 'yes'
                 else 'not repeatable' if row['repeatable_' + w] != 'yes' else 'candidate')
        row['verdict_' + w] = v
        for hold in SETS[w]['holds']:           # a star that is already flagged tells us nothing about fake steps
            row['found_%gh_ppm' % hold] = None if v == 'candidate' else smallest_found(g, hold, thr, row['rot_h'])
    row['candidate'] = 'yes' if 'candidate' in (row.get('verdict_short'), row.get('verdict_long')) else ''
    return row


def read_table(path):
    """The rows of a finished search, read back from stage2.csv as the search made them."""
    rows = []
    for rec in csv.DictReader(open(path, newline='')):
        row = {}
        for k, v in rec.items():
            if v == '':                          # not there for this star
                continue
            if k in ('mission', 'id', 'mode'):
                row[k] = v
                continue
            for kind in (int, float, str):
                try:
                    row[k] = kind(v)
                    break
                except ValueError:
                    pass
        row.setdefault('rot_h', None); row.setdefault('candidate', '')
        rows.append(row)
    return rows


def main():
    ap = argparse.ArgumentParser(description='Stage 2: model the natural fade and look for a step on top of it.')
    ap.add_argument('out_dir'); ap.add_argument('--show', metavar='ID'); ap.add_argument('--threshold', type=float)
    ap.add_argument('--workers', type=int, default=min(8, os.cpu_count() or 1), help='stars searched side by side; the numbers do not depend on it')
    ap.add_argument('--skip', metavar='FILE', help='file with star ids to leave out, one per line (for example hot stars in the Kepler list)')
    ap.add_argument('--reuse', action='store_true', help='do not search again: take the rows of the last search from stage2.csv. With --skip this gives in a second '
                    'exactly what a new search would give; it refuses when leaving stars out would move the threshold')
    a = ap.parse_args()
    if a.show:
        return show(a.out_dir, a.show)
    skip = {l.split()[0] for l in open(a.skip) if l.strip() and not l.startswith('#')} if a.skip else set()
    table = os.path.join(a.out_dir, TABLE)
    scores = lambda rs, kind: np.array([r[k] for r in rs for k in (kind + '_short', kind + '_long') if k in r])
    limit = lambda rs: a.threshold or max(5.0, float(scores(rs, 'zc').max()) + 0.5)          # above everything that chance produced
    if a.reuse:
        # A star's row depends only on its own data, its own random numbers and the threshold. So as long as the
        # threshold stays where it was, the rows of the last search are the rows a new search would give.
        if not os.path.exists(table):
            return print('no stage2.csv in %s yet: search first, without --reuse' % a.out_dir)
        if any(os.path.getmtime(p) > os.path.getmtime(table) for p in glob.glob(os.path.join(a.out_dir, '*.npz'))):
            return print('some results in %s are newer than its stage2.csv: search again without --reuse' % a.out_dir)
        was = read_table(table)
        rows = [r for r in was if r['id'] not in skip]
        if not rows:
            return print('no stars left')
        thr = limit(rows)
        if thr != limit(was):
            return print('leaving these stars out moves the threshold from %.2f to %.2f, which changes verdicts and fake-step limits: search again without --reuse' % (limit(was), thr))
        print('rows of the last search reused, nothing searched again; %d of its %d stars left out' % (len(was) - len(rows), len(was)))
    else:
        paths = [p for p in sorted(glob.glob(os.path.join(a.out_dir, '*.npz'))) if os.path.exists(p[:-4] + '.json') and os.path.basename(p)[:-4].split('_', 1)[1] not in skip]
        pool = ProcessPoolExecutor(a.workers) if a.workers > 1 else None
        run = (lambda fn, jobs: list(pool.map(fn, jobs, chunksize=8))) if pool else (lambda fn, jobs: [fn(j) for j in jobs])
        first = run(_score, paths)
        paths = [p for p, r in zip(paths, first) if r is not None]
        if not paths:
            return print('no version-%d results in %s' % (fs.VERSION, a.out_dir))
        thr = limit([r for r in first if r is not None])
        rows = run(_limits, [(p, thr) for p in paths])
        if pool:
            pool.shutdown()
    zc, zo = scores(rows, 'zc'), scores(rows, 'z')
    fields = ['mission', 'id', 'mode', 'rot_h']
    for w in SETS:
        fields += [k % w for k in ('n_%s', 'z_%s', 'end_%s_h', 'step_%s_ppm', 'level_%s', 'zc_%s', 'same_phase_noise_%s', 'z_small_%s', 'step_small_%s_ppm', 'z_big_%s', 'step_big_%s_ppm', 'same_every_time_%s',
                                   'z_early_%s', 'step_early_%s_ppm', 'z_late_%s', 'step_late_%s_ppm', 'repeatable_%s', 'verdict_%s')]
    fields += ['found_%gh_ppm' % h for w in SETS for h in SETS[w]['holds']] + ['candidate']
    if not a.reuse or len(rows) < len(was):
        with open(table, 'w', newline='') as fh:
            wr = csv.DictWriter(fh, fields)
            wr.writeheader(); wr.writerows(rows)
    q = lambda v: ' / '.join('%.1f' % p for p in np.percentile(v, [50, 90, 99, 100]))
    high = [r for r in rows if max(r.get('z_short', -9), r.get('z_long', -9)) >= thr]
    print('%d stars searched; same-phase noise curves available for %d' % (len(rows), sum(1 for r in rows if 'yes' in (r.get('same_phase_noise_short'), r.get('same_phase_noise_long')))))
    print('score with real flares    (median / 90%% / 99%% / highest): %s' % q(zo))
    print('score from chance alone   (median / 90%% / 99%% / highest): %s' % q(zc))
    print('threshold %.1f: %d stars score above it' % (thr, len(high)))
    tally = {}
    for r in high:
        for w in SETS:
            if r.get('z_' + w, -9) >= thr:
                tally[r['verdict_' + w]] = tally.get(r['verdict_' + w], 0) + 1
    print('   what became of them (per window set): ' + ', '.join('%s: %d' % kv for kv in sorted(tally.items(), key=lambda kv: -kv[1])))
    print('   candidates left: %d' % sum(1 for r in rows if r['candidate']))
    for r in sorted(rows, key=lambda r: -max(r.get('z_short', -9), r.get('z_long', -9)))[:8]:
        w = 'short' if r.get('z_short', -9) >= r.get('z_long', -9) else 'long'
        print('   %s %-10s %-5s score %5.2f  step %6s ppm to %5.2f h  n=%-3s level %5s | smaller flares %5s (%6s ppm), bigger %5s (%6s ppm) | rotation %6s h -> %s' % (
            r['mission'], r['id'], w, r['z_' + w], r['step_%s_ppm' % w], r['end_%s_h' % w], r['n_' + w], r.get('level_' + w), r.get('z_small_' + w, ''), r.get('step_small_%s_ppm' % w, ''),
            r.get('z_big_' + w, ''), r.get('step_big_%s_ppm' % w, ''), r['rot_h'], r['verdict_' + w]))
    print('smallest fake step found again, by how long it lasts after the flare peak (number of stars):')
    for w in SETS:
        for hold in SETS[w]['holds']:
            v = np.array([r.get('found_%gh_ppm' % hold) or np.inf for r in rows if r.get('n_' + w, 0) >= HALF_MIN and r.get('verdict_' + w) != 'candidate'])
            print('   %4.1f h: ' % hold + ', '.join('<=%g%%: %d' % (t / 1e4, int((v <= t).sum())) for t in (500, 1000, 2000, 5000, 10000)) + ', never: %d, of %d stars with at least %d usable flares' % (int(np.isinf(v).sum()), len(v), HALF_MIN))


if __name__ == '__main__':
    main()
