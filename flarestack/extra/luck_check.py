#!/usr/bin/env python3
"""luck_check.py: how often does a fading afterglow pass for a step by luck? Written 28 November 2026.

    python extra/luck_check.py out_v3 --skip out_v3/left_out.txt --nsim 400 --tag tess        # every star of the stored search
    python extra/luck_check.py out_v3 --id 176980970 --nsim 20000 --resample 1000            # one star, in depth

Saved records only, no download. The search (afterglow.py) calibrates its score on curves with no flare in them.
Real flares leave a fading afterglow behind, and the question here is whether such a fade, with the star's own
noise on top, gets through the five checks by luck.

For each star and window set:
  1. The search's own fade-only fit to the star's real flares is taken as the truth: the standard flare shape
     and the two slow tails, at the fitted strengths. There is no step in it.
  2. The two time constants are moved off the search's grid (each by a random factor of up to exp(+-jitter)),
     so that the search cannot fit the made-up fade exactly, as it cannot fit a real one exactly.
  3. With --scatter s, each flare's two slow tails are also multiplied by random factors (log-normal, spread s,
     mean 1): real afterglows are not the same after every flare.
  4. The star's own no-flare curves are added (same rotation phase where the search has them), as in the
     search's chance-only draws.
  5. The made-up star goes through the search and its five checks. The score uses the calibration of the real
     search, so a number here means what it means there.

Per star, --id adds: the same with many more draws; every flare left out in turn; and flares drawn again with
repeats (bootstrap), each time through the whole search.
"""
import argparse, csv, glob, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import flarestack as fs, afterglow as ag

LOW = 4.5                      # halves are only worked out for draws scoring at least this; thresholds below it cannot be asked
LEVEL, ROT, ENOUGH, SAME, REPEAT = 1, 2, 4, 8, 16
ALL = LEVEL | ROT | ENOUGH | SAME | REPEAT


class Z(dict):
    """A star's saved arrays, possibly with some flares left out or repeated; looks like an opened .npz to afterglow.py."""
    @property
    def files(self):
        return list(self.keys())


def draw(st, rng):
    """One set of no-flare curves for the star's flares: afterglow.Star.draw with our own random numbers."""
    d = st.N[rng.integers(0, len(st.N), st.n)]
    if st.matched:
        for i in np.flatnonzero(st.have.any(1)):
            d[i] = st.M[i, rng.choice(np.flatnonzero(st.have[i]))]
    return d


def halves(z, w):
    ed, tp = z[w + '_ed_s'], z[w + '_tpeak']
    big, late = ed > np.median(ed), tp > np.median(tp)
    return [~big, big, ~late, late]


def checks(g, masks, y, rot_h):
    """Score and the checks for one made-up set of curves y (one row per flare of the full star)."""
    full = g[0]
    sc, end, tau, det = full.fit(full.rhs(y), full.sumsq(y))
    zz = (sc - full.norm[0]) / full.norm[1]
    flag = 0
    lev = full.level(y, det)
    if np.isfinite(lev) and ag.LEVEL[0] <= lev <= ag.LEVEL[1]:
        flag |= LEVEL
    if not ag.tied(end, rot_h):
        flag |= ROT
    if len(g) == 5:
        flag |= ENOUGH
        if zz >= LOW and flag == (LEVEL | ROT | ENOUGH):
            r = []
            hfix = ag.end_index(full.w, end) if ag.REPAIR else None      # the repaired search: both halves at the end of the full sample
            for hg, m in zip(g[1:], masks):
                ys = y[m]
                s2, _, t2, _ = hg.fit(hg.rhs(ys), hg.sumsq(ys), hfix)
                norm = hg.norm if hfix is None else (hg.norm_h[0][hfix], hg.norm_h[1][hfix])
                r.append(((s2 - norm[0]) / norm[1], t2))
            if ag.halves_agree(r[0][0], r[0][1], r[1][0], r[1][1]):
                flag |= SAME
            if ag.halves_agree(r[2][0], r[2][1], r[3][0], r[3][1]):
                flag |= REPEAT
    return zz, flag, end, tau / full.rec * 1e6


def simulate(z, meta, rec, nsim, jitter, scatter, seed, nofade=False):
    """All made-up draws for one star. Returns {window: (scores, flags, ends, steps)} and the star's real row."""
    row, groups = ag.search(z, meta, rec, ag.star_rng(meta))
    r2 = np.random.default_rng([seed, int(meta['id'])])
    out = {}
    for w, g in groups.items():
        full, cfg = g[0], ag.SETS[w]
        t = full.t
        amp, ed = z[w + '_amp'].astype(float), z[w + '_ed_s'].astype(float)
        half = np.clip(ed / (ag.K_AREA * amp) / 3600, 0.01, 3.0)             # ag.K_AREA and ag.SHAPE: the flare shape (FLARESTACK_TEMPLATE)
        pos, tp = (t > 0), np.maximum(t, 0)
        det = full.fit(full.b_obs, full.yy)[3]
        q3, l3, b3 = det[4], det[5], det[6] * (0.0 if nofade else 1.0)
        masks = halves(z, w) if len(g) == 5 else None
        zz, fl, en, stp = np.empty(nsim, np.float32), np.zeros(nsim, np.uint8), np.empty(nsim, np.float32), np.empty(nsim, np.float32)
        for s in range(nsim):
            qq = ag.QS[q3] * np.exp(r2.uniform(-jitter, jitter))
            tau = cfg['tl'][l3] * np.exp(r2.uniform(-jitter, jitter))
            x = tp[None, :] / (qq * half[:, None])
            c1 = amp[:, None] * ag.SHAPE(x) * pos[None, :]
            e = np.exp(-tp / tau) * pos
            k1 = np.exp(scatter * r2.standard_normal(full.n) - scatter ** 2 / 2) if scatter else 1.0
            k2 = np.exp(scatter * r2.standard_normal(full.n) - scatter ** 2 / 2) if scatter else np.ones(full.n)
            truth = b3[0] * c1 + (b3[1] * full.S * k1 + b3[2] * k2)[:, None] * e[None, :]
            zz[s], fl[s], en[s], stp[s] = checks(g, masks, truth + draw(full, r2), row['rot_h'])
        out[w] = (zz, fl, en, stp, [float(v) for v in b3], float(ag.QS[q3]), float(cfg['tl'][l3]))
    return row, out


def _one(job):
    path, nsim, jitter, scatter, seed = job
    try:
        z, meta, rec = ag.load(path)
    except Exception:
        return None
    if meta.get('version') != fs.VERSION:
        return None
    row, out = simulate(z, meta, rec, nsim, jitter, scatter, seed)
    return str(meta['id']), {w: v[:2] for w, v in out.items()}


def subset(z, w, idx):
    """The star with only the flares idx of window set w (repeats allowed), and nothing of the other window set."""
    zz = Z()
    for k in z.files:
        if k.startswith(w + '_'):
            zz[k] = z[k] if k == w + '_null' else z[k][idx]
    return zz


def verdict_of(row, w, thr, enough):
    v = ag.verdict(row['z_' + w], row['end_%s_h' % w], row['level_' + w] if row.get('level_' + w) is not None else np.nan, row['rot_h'], thr)
    if v == 'ok':
        v = ('too few flares' if not enough else 'not the same every time' if row['same_every_time_' + w] != 'yes'
             else 'not repeatable' if row['repeatable_' + w] != 'yes' else 'candidate')
    return v


def _resample(job):
    path, w, idx, thr = job
    z, meta, rec = ag.load(path)
    row, _ = ag.search(subset(z, w, np.asarray(idx)), meta, rec, ag.star_rng(meta))
    return row['z_' + w], row['end_%s_h' % w], row['step_%s_ppm' % w], verdict_of(row, w, thr, len(idx) >= ag.HALF_MIN)


def threshold(out_dir, skip):
    rows = [r for r in csv.DictReader(open(os.path.join(out_dir, 'stage2.csv'))) if r['id'] not in skip]
    zc = [float(r[k]) for r in rows for k in ('zc_short', 'zc_long') if r.get(k)]
    return max(5.0, max(zc) + 0.5), rows


def main():
    ap = argparse.ArgumentParser(description='How often a fading afterglow passes the five checks by luck.')
    ap.add_argument('out_dir'); ap.add_argument('--id'); ap.add_argument('--skip'); ap.add_argument('--tag', default='run')
    ap.add_argument('--nsim', type=int, default=400); ap.add_argument('--jitter', type=float, default=0.25)
    ap.add_argument('--scatter', type=float, default=0.0); ap.add_argument('--seed', type=int, default=7)
    ap.add_argument('--nofade', action='store_true', help='leave the fade out: the star\'s no-flare curves alone, for comparison');
    ap.add_argument('--dump', action='store_true', help='with --id: also save every made-up score and its checks');
    ap.add_argument('--resample', type=int, default=0); ap.add_argument('--workers', type=int, default=min(8, os.cpu_count() or 1))
    ap.add_argument('--save', default=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out_luck'))
    a = ap.parse_args()
    os.makedirs(a.save, exist_ok=True)
    skip = {l.split()[0] for l in open(a.skip) if l.strip() and not l.startswith('#')} if a.skip else set()
    thr, table = threshold(a.out_dir, skip)
    t0 = time.time()
    if a.id:
        path = glob.glob(os.path.join(a.out_dir, '*_%d.npz' % int(a.id)))[0]
        z, meta, rec = ag.load(path)
        row, out = simulate(z, meta, rec, a.nsim, a.jitter, a.scatter, a.seed, a.nofade)
        res = dict(id=a.id, threshold=round(thr, 2), nsim=a.nsim, jitter=a.jitter, scatter=a.scatter, windows={})
        for w, (zz, fl, en, stp, b3, q3, tl3) in out.items():
            zobs = row['z_' + w]
            passed = fl == ALL
            res['windows'][w] = dict(score=zobs, fade_fit=dict(flare_shape=b3[0], tail_with_energy=b3[1], tail_common=b3[2], stretch=q3, tail_hours=tl3),
                                     sim_score_percentiles={p: round(float(np.percentile(zz, p)), 2) for p in (50, 90, 99, 99.9)}, sim_score_max=round(float(zz.max()), 2),
                                     n_above_threshold=int((zz >= thr).sum()), n_above_threshold_all_checks=int(((zz >= thr) & passed).sum()),
                                     n_at_least_observed=int((zz >= zobs).sum()), n_at_least_observed_all_checks=int(((zz >= zobs) & passed).sum()))
            print('%s window: real score %.2f; %d made-up fades: median %.2f, 99%% below %.2f, highest %.2f; above the threshold %.2f: %d (all checks passed: %d); at least the real score: %d (all checks: %d)'
                  % (w, zobs, a.nsim, np.median(zz), np.percentile(zz, 99), zz.max(), thr, (zz >= thr).sum(), ((zz >= thr) & passed).sum(), (zz >= zobs).sum(), ((zz >= zobs) & passed).sum()))
        if a.dump:
            np.savez_compressed(os.path.join(a.save, 'star_%s_%s.npz' % (a.id, 'nofade' if a.nofade else 'jitter%g_scatter%g' % (a.jitter, a.scatter))),
                                **{w + '_z': v[0] for w, v in out.items()}, **{w + '_flags': v[1] for w, v in out.items()})
        if a.resample:
            w = max(out, key=lambda k: row['z_' + k])
            n = len(z[w + '_resid'])
            pool = ProcessPoolExecutor(a.workers)
            loo = list(pool.map(_resample, [(path, w, [i for i in range(n) if i != j], thr) for j in range(n)]))
            rb = np.random.default_rng([a.seed, int(a.id), 99])
            boot = list(pool.map(_resample, [(path, w, sorted(rb.integers(0, n, n).tolist()), thr) for _ in range(a.resample)], chunksize=4))
            pool.shutdown()
            zl, zb = np.array([r[0] for r in loo]), np.array([r[0] for r in boot])
            res['leave_one_out'] = dict(window=w, n_flares=n, scores=[round(float(v), 2) for v in zl], ends_h=[r[1] for r in loo], steps_ppm=[r[2] for r in loo], verdicts=[r[3] for r in loo])
            vb = {}
            for r in boot:
                vb[r[3]] = vb.get(r[3], 0) + 1
            eb = np.array([r[1] for r in boot]); sb = np.array([r[2] for r in boot], float)
            res['bootstrap'] = dict(window=w, n=a.resample, score_percentiles={p: round(float(np.percentile(zb, p)), 2) for p in (2.5, 16, 50, 84, 97.5)},
                                    share_above_threshold=round(float((zb >= thr).mean()), 3), verdicts=vb,
                                    end_h_percentiles={p: float(np.percentile(eb, p)) for p in (16, 50, 84)}, step_ppm_percentiles={p: float(np.percentile(sb, p)) for p in (16, 50, 84)},
                                    share_same_end=round(float((eb == row['end_%s_h' % w]).mean()), 3))
            print('%s window, one flare left out in turn (%d flares): scores %.2f to %.2f; verdicts: %s' % (w, n, zl.min(), zl.max(), {v: [r[3] for r in loo].count(v) for v in set(r[3] for r in loo)}))
            print('flares drawn again with repeats, %d times: score 2.5%% %.2f, median %.2f, 97.5%% %.2f; above the threshold in %.0f%%; verdicts: %s; same end time in %.0f%%'
                  % (a.resample, np.percentile(zb, 2.5), np.median(zb), np.percentile(zb, 97.5), 100 * (zb >= thr).mean(), vb, 100 * (eb == row['end_%s_h' % w]).mean()))
        json.dump(res, open(os.path.join(a.save, 'star_%s_%s.json' % (a.id, 'nofade' if a.nofade else 'jitter%g_scatter%g' % (a.jitter, a.scatter))), 'w'), indent=1)
        print('%.0f s' % (time.time() - t0))
        return
    paths = [p for p in sorted(glob.glob(os.path.join(a.out_dir, '*.npz'))) if os.path.exists(p[:-4] + '.json') and os.path.basename(p)[:-4].split('_', 1)[1] not in skip]
    with ProcessPoolExecutor(a.workers) as pool:
        got = [r for r in pool.map(_one, [(p, a.nsim, a.jitter, a.scatter, a.seed) for p in paths], chunksize=4) if r is not None]
    ids = [g[0] for g in got]
    Zs = np.full((len(got), 2, a.nsim), np.nan, np.float32); F = np.zeros((len(got), 2, a.nsim), np.uint8)
    for i, (_, o) in enumerate(got):
        for j, w in enumerate(ag.SETS):
            if w in o:
                Zs[i, j], F[i, j] = o[w]
    name = os.path.join(a.save, '%s_jitter%g_scatter%g' % (a.tag, a.jitter, a.scatter))
    np.savez_compressed(name + '.npz', ids=np.array(ids), z=Zs, flags=F)
    have = np.isfinite(Zs)
    ok = (F == ALL) & have
    res = dict(out_dir=a.out_dir, stars=len(got), nsim=a.nsim, jitter=a.jitter, scatter=a.scatter, threshold=round(thr, 2), seconds=round(time.time() - t0))
    res['draws'] = int(have.sum())
    res['score_percentiles'] = {p: round(float(np.nanpercentile(Zs, p)), 2) for p in (50, 90, 99, 99.9, 99.99)}
    res['score_max'] = round(float(np.nanmax(Zs)), 2)
    for T in (5.0, 5.5, 6.0, round(thr, 2), 7.0, 7.5, 8.0):
        above, cand = (Zs >= T) & have, (Zs >= T) & ok
        per_search = cand.any(1).sum(0)                       # candidates in each made-up search (a star counts once)
        res['threshold_%g' % T] = dict(draws_above=int(above.sum()), draws_all_checks=int(cand.sum()),
                                       candidates_per_search_mean=round(float(per_search.mean()), 4), searches_with_one_or_more=round(float((per_search >= 1).mean()), 4),
                                       searches_with_two_or_more=round(float((per_search >= 2).mean()), 4))
    # the highest score in each made-up search, which the real search would have used to set its threshold had it been a chance-only draw
    res['highest_score_per_search_percentiles'] = {p: round(float(np.percentile(np.nanmax(Zs, axis=(0, 1)), p)), 2) for p in (5, 50, 95)}
    json.dump(res, open(name + '.json', 'w'), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
