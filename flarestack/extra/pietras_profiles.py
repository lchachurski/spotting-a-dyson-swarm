#!/usr/bin/env python3
"""pietras_profiles.py: the repaired search with the flare profiles of Pietras et al. (2022) in place of Davenport's template.
(Written on 7 December 2026 on the owner's request: "please use their model as well against our idea".)

    cd flarestack && FLARESTACK_REPAIR=1 .venv/bin/python -I extra/pietras_profiles.py --id 176980970 --nsim 2000

Pietras et al. 2022 (ApJ 935, 143; arXiv:2207.11039, their Eqs. 1 to 3, after Gryciuk et al. 2017) fit each TESS flare
with one or two profiles, each a Gaussian heating function (centre B, width C) convolved with an exponential decay (rate D),
    f(t) = A * integral from 0 to t of exp(-(x - B)^2 / C^2) * exp(-D (t - x)) dx,
and give the average profiles of their well-fitted flares, with time in units of the full width at half maximum (Table 2):
    one profile                  A 3.02  B 1.55  C 0.26  D 1.11
    two profiles, one B          A 5.08  B 1.68  C 0.11  D 9.65   plus   A 2.15  B 1.68  C 0.30  D 0.94
    two profiles, B1 and B2      A 3.96  B 1.64  C 0.22  D 3.94   plus   A 0.65  B 1.81  C 0.81  D 0.84
Each average profile is normalised here to 1 at its peak, with time counted from the peak in units of its own full width
at half maximum, and it replaces the template of Davenport et al. (2014) wherever the search uses it: in the fade model of
afterglow.py (its first term, stretched by the same grid of factors q) and in the made-up fades of luck_check.py. A flare's
width is ED / (k A), with k the area under the normalised profile (afterglow.py uses 1.8 for Davenport's template).
Everything else is the repaired search (FLARESTACK_REPAIR=1), unchanged, with each star's own random numbers, so the
template is the only difference between the rows printed here.
"""
import argparse, glob, os, sys, time
import numpy as np
from scipy.special import erf

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import afterglow as ag
import luck_check as lc

PROFILES = {'one profile': [(3.02, 1.55, 0.26, 1.11)],
            'two profiles, one B': [(5.08, 1.68, 0.11, 9.65), (2.15, 1.68, 0.30, 0.94)],
            'two profiles, B1 and B2': [(3.96, 1.64, 0.22, 3.94), (0.65, 1.81, 0.81, 0.84)]}


def gryciuk(t, A, B, C, D):
    """Eq. 1 of Pietras et al. 2022 in closed form (the convolution integrated from 0 to t)."""
    Z = (2 * B + C * C * D) / (2 * C)
    return 0.5 * np.sqrt(np.pi) * A * C * np.exp(D * (B - t) + C * C * D * D / 4) * (erf(Z) - erf(Z - t / C))


class Template:
    """A flare profile normalised to 1 at its peak, as a function of time after the peak in units of its own FWHM."""

    def __init__(self, name, comps=None):
        self.name = name
        if comps is None:                                        # Davenport et al. 2014, exactly as afterglow.py has it
            self.k, self.f = 1.8, lambda x: 0.689 * np.exp(-1.6 * x) + 0.303 * np.exp(-0.2783 * x)
            return
        t = np.linspace(0, 150, 1_500_001)
        f = sum(gryciuk(t, *c) for c in comps)
        i = int(np.argmax(f))
        above = np.flatnonzero(f >= f[i] / 2)
        fwhm = t[above[-1]] - t[above[0]]
        self.k = float(np.trapezoid(f, t) / (f[i] * fwhm))
        self.xs, self.vals = (t[i:] - t[i]) / fwhm, f[i:] / f[i]
        self.f = lambda x: np.interp(x, self.xs, self.vals, right=0.0)

    def __call__(self, x):
        return self.f(np.asarray(x, float))


TEMPLATE = None                       # None: Davenport's template through afterglow.py's own code


class PStar(ag.Star):
    """afterglow.Star with the first term of the fade model built from TEMPLATE. No random numbers are drawn here, so the
    star's chance-only curves are the same as in the published search."""

    def __init__(self, z, w, rec, rng, keep=None, nnull=None):
        super().__init__(z, w, rec, rng, keep, nnull)
        if TEMPLATE is None:
            return
        idx = np.arange(len(z[w + '_resid'])) if keep is None else np.flatnonzero(keep)
        amp, ed = z[w + '_amp'][idx], z[w + '_ed_s'][idx]
        half = np.clip(ed / (TEMPLATE.k * amp) / 3600, 0.01, 3.0)
        t = self.t
        tt = np.maximum(t, 0)[None, None, :] / (ag.QS[:, None, None] * half[None, :, None])
        self.C1 = C1 = amp[None, :, None] * TEMPLATE(tt) * (t > 0)[None, None, :]
        Wt, S, E, ST, e = self.Wt, self.S, self.E, self.ST, np.einsum
        G = self.G
        g11, g12, g13, g14 = e('ik,qik,qik->q', Wt, C1, C1), e('ik,qik,i,lk->ql', Wt, C1, S, E), e('ik,qik,lk->ql', Wt, C1, E), e('ik,qik,hk->qh', Wt, C1, ST)
        G[..., 0, 0] = g11[:, None, None]
        G[..., 0, 1] = G[..., 1, 0] = g12[:, :, None]; G[..., 0, 2] = G[..., 2, 0] = g13[:, :, None]; G[..., 0, 3] = G[..., 3, 0] = g14[:, None, :]


ag.Star = PStar                       # afterglow.build() and luck_check.simulate() now build PStar


def made_up(z, row, groups, nsim, jitter, seed):
    """luck_check.simulate with the template in the made-up fades too (same steps, same random numbers per star)."""
    r2 = np.random.default_rng([seed, int(row['id'])])
    out = {}
    for w, g in groups.items():
        full, cfg = g[0], ag.SETS[w]
        t = full.t
        amp, ed = z[w + '_amp'].astype(float), z[w + '_ed_s'].astype(float)
        k = 1.8 if TEMPLATE is None else TEMPLATE.k
        shape = (lambda x: 0.689 * np.exp(-1.6 * x) + 0.303 * np.exp(-0.2783 * x)) if TEMPLATE is None else TEMPLATE
        half = np.clip(ed / (k * amp) / 3600, 0.01, 3.0)
        pos, tp = (t > 0), np.maximum(t, 0)
        det = full.fit(full.b_obs, full.yy)[3]
        q3, l3, b3 = det[4], det[5], det[6]
        masks = lc.halves(z, w) if len(g) == 5 else None
        zz, fl = np.empty(nsim, np.float32), np.zeros(nsim, np.uint8)
        for s in range(nsim):
            qq = ag.QS[q3] * np.exp(r2.uniform(-jitter, jitter))
            tau = cfg['tl'][l3] * np.exp(r2.uniform(-jitter, jitter))
            c1 = amp[:, None] * shape(tp[None, :] / (qq * half[:, None])) * pos[None, :]
            truth = b3[0] * c1 + (b3[1] * full.S + b3[2])[:, None] * (np.exp(-tp / tau) * pos)[None, :]
            zz[s], fl[s], _, _ = lc.checks(g, masks, truth + lc.draw(full, r2), row['rot_h'])
        out[w] = (zz, fl, [float(v) for v in b3], float(ag.QS[q3]), float(cfg['tl'][l3]))
    return out


def fade_table(st, w):
    """Mean over flares of the data, the fade-only fit and the fade-plus-step fit, per hour (ppm)."""
    _, _, _, (q, l, h, b4, q3, l3, b3) = st.fit(st.b_obs, st.yy)
    test = st.Wt > 0
    avg = lambda M: np.array([M[test[:, k], k].mean() if test[:, k].any() else np.nan for k in range(M.shape[1])])
    fade = b3[0] * st.C1[q3] + (b3[1] * st.S[:, None] + b3[2]) * st.E[l3][None, :]
    both = b4[0] * st.C1[q] + (b4[1] * st.S[:, None] + b4[2]) * st.E[l][None, :] + b4[3] * st.ST[h][None, :]
    d, m3, m4 = avg(st.y), avg(fade), avg(both)
    rows = []
    for a in np.arange(0, 12, 1.0):
        kk = (st.t > a) & (st.t <= a + 1) & np.isfinite(d)
        if kk.any():
            rows.append((a, 1e6 * np.nanmean(d[kk]), 1e6 * np.nanmean(m3[kk]), 1e6 * np.nanmean(m4[kk])))
    return rows, dict(q=float(ag.QS[q3]), tail_h=float(ag.SETS[w]['tl'][l3]), flare_shape=float(b3[0]), tail_energy=float(b3[1]), tail_common=float(b3[2]))


def main():
    ap = argparse.ArgumentParser(description='The repaired search with the profiles of Pietras et al. 2022.')
    ap.add_argument('--out_dir', default='out_v3'); ap.add_argument('--id', required=True)
    ap.add_argument('--nsim', type=int, default=2000); ap.add_argument('--jitter', type=float, default=0.25); ap.add_argument('--seed', type=int, default=7)
    ap.add_argument('--threshold', type=float, default=9.2)
    a = ap.parse_args()
    if not ag.REPAIR:
        sys.exit('set FLARESTACK_REPAIR=1: the comparison is with the repaired search')
    global TEMPLATE
    temps = [Template('Davenport et al. 2014')] + [Template(n, c) for n, c in PROFILES.items()]
    print('THE PROFILES (normalised to 1 at the peak; x = time after the peak in units of the profile\'s own FWHM)')
    print('   %-26s %6s %8s %8s %8s %8s %8s   %s' % ('', 'area k', 'x=1', 'x=2', 'x=5', 'x=10', 'x=20', 'e-folding time of the tail (x 5 to 10)'))
    for T in temps:
        v = T(np.array([1.0, 2.0, 5.0, 10.0, 20.0]))
        efold = 5.0 / np.log(T(5.0) / T(10.0)) if T(10.0) > 0 else float('nan')
        print('   %-26s %6.2f %8.3f %8.3f %8.1e %8.1e %8.1e   %.2f FWHM' % (T.name, T.k, *v, efold))
    path = glob.glob(os.path.join(a.out_dir, '*_%d.npz' % int(a.id)))[0]
    z, meta, rec = ag.load(path)
    for T in temps:
        TEMPLATE = None if T.name.startswith('Davenport') else T
        t0 = time.time()
        row, groups = ag.search(z, meta, rec, ag.star_rng(meta))
        print('\n==== %s %s with the template: %s' % (meta['mission'], a.id, T.name))
        for w in groups:
            print('   %s window: %d flares, score %.2f, step %s ppm ending %.2f h, level %s; smaller/bigger flares %.2f/%.2f (%s/%s ppm), same every time: %s; earlier/later %.2f/%.2f (%s/%s ppm), repeatable: %s'
                  % (w, row['n_' + w], row['z_' + w], row['step_%s_ppm' % w], row['end_%s_h' % w], row['level_' + w], row.get('z_small_' + w, np.nan), row.get('z_big_' + w, np.nan),
                     row.get('step_small_%s_ppm' % w), row.get('step_big_%s_ppm' % w), row.get('same_every_time_' + w), row.get('z_early_' + w, np.nan), row.get('z_late_' + w, np.nan),
                     row.get('step_early_%s_ppm' % w), row.get('step_late_%s_ppm' % w), row.get('repeatable_' + w)))
            print('      verdict at threshold %.1f: %s' % (a.threshold, lc.verdict_of(row, w, a.threshold, len(groups[w]) == 5)))
        w = 'long' if 'long' in groups else list(groups)[0]
        tab, fit = fade_table(groups[w][0], w)
        print('   %s window, fade-only fit: %s' % (w, ', '.join('%s %.3g' % kv for kv in fit.items())))
        print('      hours    data  fade only  fade + step   (ppm, mean over flares)')
        for r in tab:
            print('      %4.0f-%-3.0f %6.0f %10.0f %12.0f' % (r[0], r[0] + 1, r[1], r[2], r[3]))
        if a.nsim:
            out = made_up(z, row, groups, a.nsim, a.jitter, a.seed)
            for ww, (zz, fl, b3, q3, tl3) in out.items():
                zobs, ok = row['z_' + ww], fl == lc.ALL
                print('   %s window, %d made-up fades (fitted fade %s, q %.2f, tail %.1f h): median %.2f, 99%% %.2f, highest %.2f; at least %.1f with all checks: %d; at least the real score %.2f: %d (with all checks: %d)'
                      % (ww, a.nsim, [round(v, 4) for v in b3], q3, tl3, np.median(zz), np.percentile(zz, 99), zz.max(), a.threshold, int(((zz >= a.threshold) & ok).sum()),
                         zobs, int((zz >= zobs).sum()), int(((zz >= zobs) & ok).sum())))
        print('   (%.0f s)' % (time.time() - t0))


if __name__ == '__main__':
    main()
