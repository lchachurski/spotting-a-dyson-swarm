"""Round 1, point 3. The 27% counts any star of a simulated search. How often does a simulated search hold a star that
passes all checks AND is as far above its own simulated fades as TIC 176980970 is above its own? Saved dumps only."""
import os, sys, csv, numpy as np
FS = os.getcwd(); sys.path[:0] = [FS, os.path.join(FS, 'extra')]
import afterglow as ag, luck_check as lc
dz = np.load('out_luck/tess_jitter0.25_scatter0.npz')
Z, F, sid = dz['z'], dz['flags'], [str(x) for x in dz['ids']]
rows = {r['id']: r for r in csv.DictReader(open('out_v3/stage2.csv'))}
print('dump: z', Z.shape, 'flags', F.shape)
j = 1                                           # long window
test = np.array([(s in rows) and bool(rows[s].get('n_long')) and int(rows[s]['n_long']) >= 12 and np.isfinite(Z[i, j]).all() for i, s in enumerate(sid)])
Zl, Fl = Z[test, j], F[test, j]
ids = [s for s, t in zip(sid, test) if t]
zr = np.array([float(rows[s]['z_long']) for s in ids])
mean, std = Zl.mean(1), np.maximum(Zl.std(1), 1e-6)
dev_real = (zr - mean) / std
above = zr > Zl.max(1)
print('testable stars %d; above all their own 400 simulated fades: %d' % (len(ids), above.sum()))
def checks(r, w='long'):
    if not r.get('same_every_time_' + w):
        return None
    lev = float(r['level_' + w]) if r.get('level_' + w) else np.nan
    rot = float(r['rot_h']) if r.get('rot_h') else None
    v = ag.verdict(float(r['z_' + w]), float(r['end_%s_h' % w]), lev, rot, -1e9)
    return v == 'ok' and r['same_every_time_' + w] == 'yes' and r['repeatable_' + w] == 'yes'
print('the stars above all their own simulated fades: id, score, spreads above own mean, verdict in the first search, meets checks 2 to 5')
for i in np.argsort(-dev_real):
    if above[i]:
        r = rows[ids[i]]
        print('   %-11s z %5.2f  dev %4.1f  %-28s %s' % (ids[i], zr[i], dev_real[i], r['verdict_long'], checks(r)))
# share of simulated candidates by star
T = 6.67
cand = (Zl >= T) & (Fl == lc.ALL)
per_star = cand.sum(1); order = np.argsort(-per_star); tot = per_star.sum()
me = ids.index('176980970')
print('simulated candidates at %.2f in the long window: %d in 400 searches (%.2f per search); from the 10 most prone stars %.0f%%, from 50: %.0f%%; stars with none: %d of %d; TIC 176980970: %d'
      % (T, tot, tot / 400, 100 * per_star[order[:10]].sum() / tot, 100 * per_star[order[:50]].sum() / tot, (per_star == 0).sum(), len(ids), per_star[me]))
print('TIC 176980970: real score %.2f; own simulated fades: mean %.2f, spread %.2f, highest %.2f; real lies %.2f spreads above' % (zr[me], mean[me], std[me], Zl[me].max(), dev_real[me]))
# search-wide: a passing star that is as far above its own simulated fades as the real star (leave the simulated value itself out of its star's mean and spread)
n = Zl.shape[1]
s1, s2 = Zl.sum(1, keepdims=True), (Zl ** 2).sum(1, keepdims=True)
m_loo = (s1 - Zl) / (n - 1)
sd_loo = np.sqrt(np.maximum((s2 - Zl ** 2) / (n - 1) - m_loo ** 2, 1e-12))
dev_sim = (Zl - m_loo) / sd_loo
for T in (6.67, 7.92):
    for D in (0.0, 3.0, dev_real[me]):
        hit = ((Zl >= T) & (Fl == lc.ALL) & (dev_sim >= D)).any(0)
        print('   simulated searches holding a star that passes all checks with score >= %.2f and lies >= %.1f spreads above its own fades: %3d of %d (%.1f%%)' % (T, D, hit.sum(), n, 100 * hit.mean()))
# the same without a score threshold: any passing star that far above its own fades
hit = ((Fl == lc.ALL) & (dev_sim >= dev_real[me])).any(0)
print('   ... passing checks 2 to 5 at any score and >= %.1f spreads above its own fades: %d of %d (%.1f%%)' % (dev_real[me], hit.sum(), n, 100 * hit.mean()))
print('   stars per simulated search that lie >= %.1f spreads above their own fades (any checks): %.2f; real search: %d' % (dev_real[me], (dev_sim >= dev_real[me]).sum(0).mean(), (dev_real >= dev_real[me]).sum()))
far = np.where(dev_real >= dev_real[me] - 1e-9)[0]
print('real stars at least as far above their own simulated fades as TIC 176980970 (%d): id, score, spreads, meets checks 2 to 5' % len(far))
for i in far[np.argsort(-dev_real[far])]:
    print('   %-11s z %5.2f  dev %4.1f  %s' % (ids[i], zr[i], dev_real[i], checks(rows[ids[i]])))
# round 2, point 2: the same in the region of high scores
for T in (6.67, 7.92):
    sim = ((Zl >= T) & (dev_sim >= dev_real[me])).sum(0).mean(); real = int(((zr >= T) & (dev_real >= dev_real[me] - 1e-9)).sum())
    simp = ((Zl >= T) & (dev_sim >= dev_real[me]) & (Fl == lc.ALL)).sum(0).mean()
    print('   score >= %.2f and >= %.1f spreads above own fades: simulated stars per search %.2f (of them passing all checks %.3f); real search: %d' % (T, dev_real[me], sim, simp, real))
far_sim = (dev_sim >= dev_real[me]); print('   simulated stars that far above their own fades: share that passes all checks %.1f%%; chance that none of 12 such stars passes: %.0f%%'
      % (100 * (far_sim & (Fl == lc.ALL)).sum() / far_sim.sum(), 100 * (1 - (far_sim & (Fl == lc.ALL)).sum() / far_sim.sum()) ** 12))
