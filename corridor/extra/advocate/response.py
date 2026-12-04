#!/usr/bin/env python3
"""What the search would really have found (points 1.3 and 1.6 of the debate of 29 November 2026).

The paper's first sensitivity took, for each planet, the noise of the height at other orbital phases and asked how
high a lane must be to reach the threshold. Two things were left out:

1. Self-contamination. The comparison phases are fitted in windows that reach days beyond the ramps. For short
   orbits these windows contain the lane of the real transit, so the "noise" grows with the lane.
2. The shape. The trial shapes are straight ramps for a central transit, at distances 0.15 to 0.8 of the planet's.
   A real lane at impact parameter b has longer ramps (in units of the transit) and a curved rise.

Here each planet gets a noise-free light curve that holds only the lane, with the exact shape for its own period,
transit duration, mask and catalogue impact parameter. The tool's own fit (corridor.epoch_sums) is run on it at the
transit and at the 60 comparison phases, for every trial distance. That gives the response of every fitted height
to a lane of unit height. With the heights and noise actually measured for the planet, the statistic z follows for
any lane. No light curve is read; nothing is downloaded.

    ../flarestack/.venv/bin/python extra/advocate/response.py            # all planets, about 10 minutes on 8 cores
    ../flarestack/.venv/bin/python extra/advocate/response.py --pilot    # six planets, for timing
"""
import csv, json, os, sys, time
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import corridor as C

RUNS = [('out', 'P > 100 d', 6.3), ('out_20to100', 'P = 20-100 d', 5.9), ('out_cool_5to20', 'cool stars, P = 5-20 d', 5.0)]
X_TRUE = (0.05, 0.1, 0.2, 0.3, 0.5)
FRACS = (3e-4, 1e-3, 1e-2, 1e-1)
MARGIN = 1.3              # the model's score against the tool's full analysis on made-up light curves: see validate_response.py
NEED = 4                  # usable transits that the search needs before it can flag a planet (its third condition)
DT = 0.0204
NDRAW = 200
OUT = os.path.join(HERE, 'extra', 'advocate', 'response.csv')


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return np.nan


def lane(t, T, x, b):
    """Extra light of a lane of unit top height: the part of the stellar disc that the hole uncovers, exact for two discs."""
    rho = 1.0 - x
    v = 2.0 * np.sqrt(max(1 - b * b, 1e-6)) / T
    D = x * np.sqrt((v * t) ** 2 + b * b)
    A = np.zeros_like(D)
    A[D <= x] = np.pi * rho * rho
    m = (D > x) & (D < 2 - x)
    d = D[m]
    a1 = np.arccos(np.clip((d * d + rho * rho - 1) / (2 * d * rho), -1, 1))
    a2 = np.arccos(np.clip((d * d + 1 - rho * rho) / (2 * d), -1, 1))
    A[m] = rho * rho * a1 + a2 - 0.5 * np.sqrt(np.clip((-d + rho + 1) * (d + rho - 1) * (d - rho + 1) * (d + rho + 1), 0, None))
    return A / (np.pi * rho * rho)


def response(P, T, hw, xt, b, exact=True, Tc=None):
    """Fitted height per unit lane height: at the transit (r0) and at the comparison phases (c), for each trial distance.
    T is the catalogue's transit length (first to last contact), which the tool's trial shapes use. Tc is the time the
    planet's centre spends on the disc, which is how long the top of a real lane lasts (point 2.5 of the debate)."""
    Tc = T if Tc is None else Tc
    half_max = (T / 2 + T * (1 - C.FS[0]) / C.FS[0]) * 2 + C.PAD_MIN_D
    span = max(P + half_max + 1.0, 1.5 * P)
    t = np.arange(-span, P + span, DT)
    y = np.zeros(len(t))
    kmin, kmax = int(np.floor(t[0] / P)) - 1, int(np.ceil(t[-1] / P)) + 1
    good = np.ones(len(t), bool)
    for k in range(kmin, kmax + 1):
        y += lane(t - k * P, Tc, xt, b) if exact else C.template(t - k * P, T, xt)
        good &= np.abs(t - k * P) > hw
    y = 1.0 + 1e-3 * y
    seg = np.zeros(len(t), int)
    one = np.ones(2)
    r0, c = [], []
    for f in C.FS:
        row = []
        for tc in np.concatenate([[0.0], C.PHASES * P]):
            s = C.epoch_sums(t, y, seg, good, tc, T, f, hw)
            row.append(np.nan if s is None else float((one @ s[1]) / max(one @ s[0] @ one, 1e-30)) * 1e3)
        r0.append(row[0]); c.append(row[1:])
    return np.array(r0), np.array(c)


def found(pl, r0, c, H, rng, need=0):
    if not hasattr(rng, 'standard_normal'):
        rng = np.random.default_rng(rng)                    # a seed: the same draws at every call, so that z rises steadily with H
    """Does a lane of top height H (ppm) reach the planet's threshold? Median over draws of the unknown null heights.
    need: count only trial distances at which the planet has that many usable transits."""
    zs = np.full((NDRAW, len(C.FS)), -np.inf)
    for j, f in enumerate(C.FS):
        p = pl['per_f'].get(float(f))
        if p is None or p.get('noise_ppm') in (None, 0) or p.get('bump_ppm') is None or not np.isfinite(r0[j]):
            continue
        if (p.get('epochs') or 0) < need:
            continue
        cj = c[j][1:]                                       # the first comparison phase is the control and is kept out
        ok = np.isfinite(cj)
        if ok.sum() < 8:
            continue
        null = p['centre_ppm'] + p['noise_ppm'] * rng.standard_normal((NDRAW, ok.sum())) + H * cj[ok][None, :]
        med = np.median(null, axis=1)
        sd = 1.4826 * np.median(np.abs(null - med[:, None]), axis=1)
        zs[:, j] = (p['bump_ppm'] + H * r0[j] - med) / sd
    z = zs.max(axis=1)
    return float(np.median(z))


def one_planet(pl):
    rng = np.random.default_rng(int(pl['koi'][1:6]) * 100 + int(pl['koi'][-2:]))
    out = dict(koi=pl['koi'], run=pl['run'], period=pl['period'], b=pl['b'], tc_over_t=round(pl['Tc'] / pl['T'], 3))
    for xt in X_TRUE:
        r0, c = response(pl['period'], pl['T'], pl['hw'], xt, pl['b'], exact=True, Tc=pl['Tc'])
        j = int(np.argmin(np.abs(C.FS - xt)))
        out['r0_x%g' % xt] = round(float(np.nanmax(r0)) if np.isfinite(r0).any() else np.nan, 3)        # best response of any trial shape
        cc = c[j][1:]
        out['contam_x%g' % xt] = int((np.abs(cc[np.isfinite(cc)]) > 0.02).sum())                        # comparison phases that see the lane
        for fr in FRACS:
            H = 1e6 * fr * (1 - xt) ** 2
            out['z_x%g_f%g' % (xt, fr)] = round(found(pl, r0, c, H, rng), 2)
        seed = int(pl['koi'][1:6]) + 7
        target = MARGIN * pl['thr']
        for key, need in (('fmin', 0), ('fmin4', NEED)):       # fmin4: at a trial distance with four usable transits or more
            zf = lambda lf: found(pl, r0, c, 1e6 * 10 ** lf * (1 - xt) ** 2, seed, need)
            if zf(0.0) < target:
                out['%s_x%g' % (key, xt)] = ''                 # no lane, however deep, reaches the threshold: the ceiling
                continue
            lo, hi = -6.0, 0.0
            if zf(lo) >= target:
                hi = lo
            for _ in range(22):
                mid = (lo + hi) / 2
                if hi - lo < 0.01:
                    break
                if zf(mid) >= target:
                    hi = mid
                else:
                    lo = mid
            out['%s_x%g' % (key, xt)] = '%.3e' % (10 ** hi)
        j4 = [p.get('epochs') or 0 for p in (pl['per_f'].get(float(f)) or {} for f in C.FS)]
        out['nostat_x%g' % xt] = int(pl['per_f'].get(float(C.FS[j]), {}).get('z') is None)      # no statistic at the nearest trial distance
        out['max_epochs'] = max(j4)
        if xt in (0.2, 0.3, 0.5):                               # the paper's first count, for comparison: straight ramps, central, no contamination
            p = pl['per_f'].get(float(xt))
            for fr in FRACS:
                H = 1e6 * fr * (1 - xt) ** 2
                out['old_x%g_f%g' % (xt, fr)] = '' if p is None or p.get('noise_ppm') in (None, 0) or p.get('bump_ppm') is None else int(
                    pl['thr'] * p['noise_ppm'] - (p['bump_ppm'] - p['centre_ppm']) <= H)
    out['thr'] = pl['thr']
    return out


def planets():
    cat = {r['kepoi_name']: r for r in csv.DictReader(open(os.path.join(HERE, 'data_catalogs', 'koi_cumulative.csv')))}
    pls = []
    for run, title, thr in RUNS:
        for r in csv.DictReader(open(os.path.join(HERE, run, 'search.csv'))):
            j = json.load(open(os.path.join(HERE, run, r['koi'] + '.json')))
            b = num(cat[r['koi']]['koi_impact']); k = num(cat[r['koi']]['koi_ror'])
            bb = float(np.clip(b, 0, 0.95)) if np.isfinite(b) else 0.0
            kk = k if np.isfinite(k) else 0.0
            T = num(r['duration_h']) / 24
            Tc = T * np.sqrt(1 - bb * bb) / np.sqrt(max((1 + kk) ** 2 - bb * bb, 1e-9))      # centre on the disc, from first-to-last contact
            pls.append(dict(koi=r['koi'], run=run, thr=thr, period=num(r['period_d']), T=T, Tc=Tc, hw=j['mask_half_h'] / 24,
                            b=bb, b_cat=b, per_f={p['f']: p for p in j['per_f']}))
    return pls


def summary(rows):
    print('\nplanets in which a lane reaches the threshold, with self-contamination and the real shape (first count of the paper in brackets)')
    for run, title, thr in RUNS:
        rr = [r for r in rows if r['run'] == run]
        print('%s: %d planets' % (title, len(rr)))
        for xt in X_TRUE:
            s = '  swarm at %.2f: ' % xt
            for fr in FRACS:
                n = sum(float(r['z_x%g_f%g' % (xt, fr)]) >= thr for r in rr)
                old = ''
                if xt in (0.2, 0.3, 0.5):
                    old = ' [%d]' % sum(str(r['old_x%g_f%g' % (xt, fr)]) == '1' for r in rr)
                s += 'f=%g%%: %4d%s   ' % (100 * fr, n, old)
            r0 = np.array([float(r['r0_x%g' % xt]) for r in rr]); cn = np.array([int(r['contam_x%g' % xt]) for r in rr])
            s += '| median response %.2f; planets with more than half of the 59 comparison phases seeing the lane: %d' % (np.nanmedian(r0), (cn > 29).sum())
            print(s)
    for xt in (0.2, 0.3):
        for fr in (1e-3, 1e-2):
            n = sum(float(r['z_x%g_f%g' % (xt, fr)]) >= float(r['thr']) for r in rows)
            print('all samples, swarm at %.1f, f=%g%%: %d planets (limit %.2f%%)' % (xt, 100 * fr, n, 300.0 / max(n, 1)))


if __name__ == '__main__':
    pls = planets()
    if '--pilot' in sys.argv:
        pick = [p for p in pls if p['koi'] in ('K00087.01', 'K01900.01', 'K02384.01')] + pls[700:701] + pls[1900:1902]
        for p in pick:
            t0 = time.time(); o = one_planet(p)
            print('%s P=%.1f d T=%.1f h b=%.2f: %.1f s | ' % (p['koi'], p['period'], p['T'] * 24, p['b'], time.time() - t0) +
                  '  '.join('x=%g: r0 %.2f, contaminated phases %d, z(0.1%%)=%.1f' % (xt, o['r0_x%g' % xt], o['contam_x%g' % xt], o['z_x%g_f0.001' % xt]) for xt in X_TRUE))
        sys.exit()
    t0 = time.time()
    with Pool(8) as pool:
        rows = pool.map(one_planet, pls, chunksize=8)
    keys = list(rows[0].keys())
    with open(OUT, 'w', newline='') as fh:
        w = csv.DictWriter(fh, keys); w.writeheader(); w.writerows(rows)
    print('%d planets in %.0f s; table %s' % (len(rows), time.time() - t0, os.path.relpath(OUT, HERE)))
    print('impact parameter in the catalogue: above 0.7 for %d planets, above 0.95 (taken as 0.95) for %d, missing (taken as 0) for %d' % (
        sum(p['b_cat'] > 0.7 for p in pls if np.isfinite(p['b_cat'])), sum(p['b_cat'] > 0.95 for p in pls if np.isfinite(p['b_cat'])), sum(not np.isfinite(p['b_cat']) for p in pls)))
    summary(rows)
