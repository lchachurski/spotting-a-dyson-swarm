"""Round 2, point 1. The simulated afterglows take each star's fitted fade as the truth. That fade has two slow tails:
one that grows with the flare's energy and one that is the same after every flare ("common"). Which kind do real stars
have, and how unusual is the tail of TIC 176980970? Saved stacks and the saved simulated searches only."""
import os, sys, csv, warnings, numpy as np
from multiprocessing import Pool
warnings.filterwarnings('ignore')
FS = os.getcwd(); sys.path[:0] = [FS, os.path.join(FS, 'extra')]
import afterglow as ag, luck_check as lc

def one(sid):
    try:
        z, meta, rec = ag.load(os.path.join(FS, 'out_v3', 'tess_%s.npz' % sid))
        st = ag.Star(z, 'long', rec.get('long', 1.0), np.random.default_rng(1))
    except Exception:
        return None
    b, yy = st.rhs(st.y), st.sumsq(st.y)
    G3, b3 = st.G[:, :, 0, :3, :3], b[:, :, 0, :3]
    chi, beta_free = {}, None
    for name, idx in (('none', [0]), ('energy', [0, 1]), ('common', [0, 2]), ('free', [0, 1, 2])):
        g, beta = ag.nnls_grid(G3[..., idx, :][..., :, idx], b3[..., idx])
        chi[name] = float(yy - g.max())
        if name == 'free':
            q, l = np.unravel_index(int(np.argmax(g)), g.shape); beta_free = beta[q, l]
    g4, _ = ag.nnls_grid(st.G, b)
    ge, _ = ag.nnls_grid(st.G[..., [0, 1, 3], :][..., :, [0, 1, 3]], b[..., [0, 1, 3]])
    ed = z['long_ed_s'].astype(float); big = ed > np.median(ed)
    return dict(id=sid, n=len(ed), ratio=float(np.median(ed[big]) / np.median(ed[~big])), span=float(ed.max() / ed.min()), **{'chi_' + k: v for k, v in chi.items()},
                b_energy=float(beta_free[1]), b_common=float(beta_free[2]), step_free=chi['free'] - float(yy - g4.max()), step_energy=chi['energy'] - float(yy - ge.max()))

if __name__ == '__main__':
    rows = [r for r in csv.DictReader(open('out_v3/stage2.csv')) if r['n_long'] and int(r['n_long']) >= 12]
    with Pool(8) as p:
        res = [r for r in p.map(one, [r['id'] for r in rows], chunksize=20) if r]
    R = {r['id']: r for r in res}
    me = R['176980970']
    print('== tails: %d testable TESS stars (long window)' % len(res))
    print('TIC 176980970: %d flares, energies span a factor of %.1f (halves %.1f). chi-square of the fade-only fits: no slow tail %.1f; tail growing with energy %.1f; common tail %.1f; both free %.1f'
          % (me['n'], me['span'], me['ratio'], me['chi_none'], me['chi_energy'], me['chi_common'], me['chi_free']))
    print('   gain from the step: against the free fade %.1f; against a fade whose tail must grow with energy %.1f' % (me['step_free'], me['step_energy']))
    kind = lambda r: 'both' if r['b_energy'] > 0 and r['b_common'] > 0 else 'with energy only' if r['b_energy'] > 0 else 'common only' if r['b_common'] > 0 else 'none'
    def table(sel, label):
        k = [kind(r) for r in sel]
        print('   %-64s %4d stars: common only %3.0f%%, with energy only %3.0f%%, both %3.0f%%, none %3.0f%%' % (label, len(sel), *(100 * k.count(x) / max(len(sel), 1) for x in ('common only', 'with energy only', 'both', 'none'))))
    table(res, 'all testable stars')
    strong = [r for r in res if r['chi_none'] - r['chi_free'] >= 9]
    table(strong, 'stars with a clear slow tail (gain of 9 or more)')
    for lo in (2.0, 3.0):
        w = [r for r in strong if r['ratio'] >= lo]
        table(w, '... whose halves differ by %g or more in energy' % lo)
        D = np.array([r['chi_energy'] - r['chi_common'] for r in w]); dme = me['chi_energy'] - me['chi_common']
        print('      "common" fits better than "grows with energy" by (chi-square): middle value %+.1f; 10%% and 90%% points %+.1f, %+.1f; TIC 176980970: %+.1f; stars with as much or more: %d of %d (%.0f%%)'
              % (np.median(D), np.percentile(D, 10), np.percentile(D, 90), dme, (D >= dme).sum(), len(D), 100 * (D >= dme).mean()))
    # which stars make the simulated candidates
    dz = np.load('out_luck/tess_jitter0.25_scatter0.npz')
    Z, F, sid = dz['z'], dz['flags'], [str(x) for x in dz['ids']]
    cand = {s: int(((Z[i, 1] >= 6.67) & (F[i, 1] == lc.ALL)).sum()) for i, s in enumerate(sid) if s in R}
    tot = sum(cand.values()); prod = [R[s] for s, c in cand.items() if c > 0]
    table(prod, 'stars that produce a simulated candidate (score 6.67, long window)')
    for kd in ('common only', 'with energy only', 'both', 'none'):
        print('      share of the %d simulated candidates from stars with tail "%s": %.0f%%' % (tot, kd, 100 * sum(c for s, c in cand.items() if kind(R[s]) == kd) / tot))
    np.save('out_luck/advocate_tails.npy', np.array(res, dtype=object), allow_pickle=True)
    # scale-free: how much of the slow tail's gain does "grows with energy" alone capture?
    f = lambda r: (r['chi_none'] - r['chi_energy']) / max(r['chi_none'] - r['chi_free'], 1e-9)
    for lo in (2.0, 3.0):
        w = [r for r in strong if r['ratio'] >= lo]; v = np.array([f(r) for r in w])
        print('   clear tail, halves differ by %g or more: share of the tail that "grows with energy" alone captures: middle value %.0f%%; TIC 176980970: %.0f%%; stars with as little or less: %d of %d (%.0f%%)'
              % (lo, 100 * np.median(v), 100 * f(me), (v <= f(me)).sum(), len(v), 100 * (v <= f(me)).mean()))
    # round 3, point 1: is a "common" tail really the same after bigger and smaller flares?
    def halves_level(r):
        z, meta, rec = ag.load(os.path.join(FS, 'out_v3', 'tess_%s.npz' % r['id']))
        import flarestack as fs
        t = fs.lags(fs.WINDOWS['long']); R = z['long_resid'].astype(float); ed = z['long_ed_s'].astype(float)
        e = np.array([np.nanmean(x[(t > 2.0) & (t <= 6.0)]) if np.isfinite(x[(t > 2.0) & (t <= 6.0)]).any() else np.nan for x in R])
        big = ed > np.median(ed)
        return np.nanmean(e[big]), np.nanmean(e[~big])
    for kd in ('common only', 'with energy only', 'both'):
        w = [r for r in strong if r['ratio'] >= 2.0 and kind(r) == kd]
        lv = np.array([halves_level(r) for r in w]); ok = np.isfinite(lv).all(1); lv = lv[ok]
        rat = np.median([r['ratio'] for r in w])
        print('   tail "%s", halves differ by 2 or more (middle value %.1f): %d stars; level at 2 to 6 h higher after the bigger half in %.0f%%; summed levels bigger/smaller %.2f (as energy to the power %.2f)'
              % (kd, rat, len(lv), 100 * (lv[:, 0] > lv[:, 1]).mean(), lv[:, 0].sum() / lv[:, 1].sum(), np.log(lv[:, 0].sum() / lv[:, 1].sum()) / np.log(rat)))
