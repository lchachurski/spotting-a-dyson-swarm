#!/usr/bin/env python3
"""corridor.py: idea 2, the sunlit corridor.

A swarm that leaves a clear lane along the line from its star to the home planet makes the star BRIGHTER
around every transit of that planet. Seen from afar the lane is a round hole in the veil; it slides across
the star's face more slowly than the planet does. With the swarm at a share f of the planet's distance:

    hole radius          (1 - f) star radii
    star at its brightest for exactly the transit's own duration T
    a straight ramp of   T (1 - f) / f   on each side
    extra light at top   (share of starlight the swarm blocks) x (1 - f)^2

So the shape is known up to f and a height. The transit itself is masked: the planet's dip sits on the flat
top. What is fitted are the two ramps either side of every transit, against a smooth local baseline.

    python corridor.py targets                          # the long-period Kepler planets and candidates
    python corridor.py star --koi K00087.01 --plot      # one planet: numbers and a picture
    python corridor.py batch --list targets.txt         # all; resumes; streams and deletes the light curves
    python corridor.py report

How sure a bump is, is judged against the same star: the same fit is made at 60 other phases of the planet's
orbit, where no lane can point at us.
"""
import argparse, csv, json, os, sys, time, urllib.parse
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'flarestack'))
import flarestack as fs                      # archive access and file reading are shared with the flare tool

VERSION = 2                                  # 2: the transit mask follows the dip actually seen, not only the catalogue's duration
FS = np.array([0.15, 0.2, 0.3, 0.4, 0.5, 0.65, 0.8])      # trial distances of the swarm, as a share of the planet's
PAD_MIN_D = 2.0                              # baseline on each side of the bump: at least this many days
PHASES = np.linspace(0.18, 0.82, 60)         # other orbital phases used as "no lane here" comparisons
ORDER = 2                                    # the local baseline is a parabola per unbroken stretch
KOI_TABLE = os.path.join(HERE, 'data_catalogs', 'koi_cumulative.csv')
KOI_COLS = ('kepid,kepoi_name,kepler_name,koi_disposition,koi_period,koi_time0bk,koi_duration,koi_depth,koi_prad,koi_sma,koi_dor,koi_ror,'
            'koi_impact,koi_srad,koi_smass,koi_steff,koi_kepmag,koi_num_transits,koi_model_snr,koi_insol')
FIELDS = ['koi', 'kepid', 'name', 'disposition', 'period_d', 'duration_h', 'depth_ppm', 'kepmag', 'files', 'mb', 'mask_half_h', 'dip_half_h', 'dip_wider', 'epochs', 'f_best', 'bump_ppm', 'z', 'z_chance',
          'before_ppm', 'after_ppm', 'early_ppm', 'late_ppm', 'epochs_up', 'noise_f03_ppm', 'noise_f05_ppm', 'seconds', 'error']


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return np.nan


def koi_table():
    """The Kepler list of planets, candidates and false alarms (NASA Exoplanet Archive), fetched once."""
    if not os.path.exists(KOI_TABLE):
        os.makedirs(os.path.dirname(KOI_TABLE), exist_ok=True)
        url = 'https://exoplanetarchive.ipac.caltech.edu/TAP/sync?' + urllib.parse.urlencode({'query': 'select %s from cumulative' % KOI_COLS, 'format': 'csv'})
        with open(KOI_TABLE + '.part', 'wb') as fh:
            fh.write(fs.http_get(url, timeout=600))
        os.replace(KOI_TABLE + '.part', KOI_TABLE)
    return list(csv.DictReader(open(KOI_TABLE)))


def margin(T):
    """Days masked beyond a transit's own duration on each side: timing errors, and ingress and egress."""
    return max(1.5 / 24, 0.2 * T)


def template(x, T, f):
    """The bump's shape: 1 while the planet is in front of the star, then a straight ramp down to 0.
    x: days from mid-transit; T: transit duration in days; f: swarm distance as a share of the planet's."""
    return np.clip(1 - (np.abs(x) - T / 2) / (T * (1 - f) / f), 0, 1)


def read_star(kic, cache, keep=False, column='PDCSAP_FLUX'):
    """All long-cadence quarters of one star: time, brightness (each quarter divided by its median), quarter index."""
    from astropy.io import fits
    urls = fs.kepler_urls(kic, 'long')
    if not urls:
        return None
    paths = list(fs._fetch_pool().map(lambda u: fs.fetch(u[1], cache), urls))
    mb = sum(os.path.getsize(p) for p in paths) / 1e6
    T, F, S = [], [], []
    for q, p in enumerate(paths):
        with fits.open(p, memmap=False) as h:
            d = h[1].data
            t, f, qual = np.asarray(d['TIME'], float), np.asarray(d[column], float), np.asarray(d['SAP_QUALITY'])
        ok = np.isfinite(t) & np.isfinite(f) & ((qual & fs.QUALITY['kepler']) == 0)
        if ok.sum() > 50:
            sq = np.full(int(ok.sum()), 100 * q)
            if column != 'PDCSAP_FLUX':                       # the less processed data jump at every gap: a baseline of its own after each
                sq = sq + np.concatenate([[0], np.cumsum(np.diff(t[ok]) > 0.4)])
            T.append(t[ok]); F.append(f[ok] / np.median(f[ok])); S.append(sq)
    if not keep:
        for p in paths:
            os.remove(p)
    if not T:
        return None
    t, f, s = np.concatenate(T), np.concatenate(F), np.concatenate(S)
    o = np.argsort(t)
    return t[o], f[o], s[o], len(paths), mb


def dip_half_width(t, y, koi, good_others):
    """Half-width, in days, of the dip actually seen at the catalogued transit times (None if no clear dip).
    All transits are laid on top of each other against a straight line through the hours well outside; the dip
    reaches as far out as the folded curve stays clearly low (see below). Timing errors and a listed duration
    that is too short both show up as a wider dip."""
    P, t0, T = num(koi['koi_period']), num(koi['koi_time0bk']), num(koi['koi_duration']) / 24
    if not (np.isfinite(P) and np.isfinite(t0) and np.isfinite(T)) or P <= 0 or T <= 0:
        return None
    reach = 3 * T + 1.0
    X, Y = [], []
    for n in range(int(np.ceil((t[0] - t0) / P)), int(np.floor((t[-1] - t0) / P)) + 1):
        tc = t0 + n * P
        i0, i1 = np.searchsorted(t, [tc - reach, tc + reach])
        x, yy, ok = t[i0:i1] - tc, y[i0:i1], good_others[i0:i1]
        far = ok & (np.abs(x) > 2 * T + 0.5)
        if (far & (x < 0)).sum() < 10 or (far & (x > 0)).sum() < 10:
            continue
        c = np.polyfit(x[far], yy[far], 1)
        near = ok & (np.abs(x) <= 2 * T + 0.5)
        X.append(x[near]); Y.append(yy[near] - np.polyval(c, x[near]))
    if not X:
        return None
    x, v = np.concatenate(X), np.concatenate(Y)
    bw = max(0.0417, T / 12)                                  # bins of 1 hour, wider for long transits
    k = np.floor(np.abs(x) / bw).astype(int)
    nb = int(k.max()) + 1
    cnt = np.bincount(k, minlength=nb); mean = np.bincount(k, weights=v, minlength=nb) / np.maximum(cnt, 1)
    outer = (np.arange(nb) * bw > 1.5 * T + 0.25) & (cnt >= 3)
    if outer.sum() < 4:
        return None
    sig = 1.4826 * np.median(np.abs(mean[outer] - np.median(mean[outer])))
    depth = num(koi.get('koi_depth')) * 1e-6
    # "low" means clearly part of the dip: beyond the noise AND at least half as deep as the transit itself.
    # Without the second condition the slow changes of a spotted star pass for a dip many hours wide.
    low = (mean < -max(3 * sig, 0.5 * depth if np.isfinite(depth) and depth > 0 else 0.0, 1e-9)) & (cnt >= 3)
    if not low[: max(1, int(T / 2 / bw))].any():              # no clear dip at the listed time
        return None
    w = 0
    for i in range(nb):                                       # outwards from mid-transit, until two bins in a row are back to normal
        if low[i]:
            w = i + 1
        elif i + 1 < nb and not low[i + 1]:
            break
    return float(w * bw)


def mask_half(T, dip=None):
    """Days left out on each side of mid-transit: the listed duration plus a margin, or the dip actually seen plus an hour, whichever is wider."""
    return max(T / 2 + margin(T), (dip + 1.0 / 24) if dip else 0.0)


def transit_mask(t, kois, widths=None):
    """True where no known transit of any object of this star is under way (false alarms included: their dips are real dips)."""
    good = np.ones(len(t), bool)
    for k in kois:
        P, t0, T = num(k['koi_period']), num(k['koi_time0bk']), num(k['koi_duration']) / 24
        if not (np.isfinite(P) and np.isfinite(t0) and np.isfinite(T)) or P <= 0:
            continue
        n0, n1 = int(np.ceil((t[0] - t0) / P)) - 1, int(np.floor((t[-1] - t0) / P)) + 1
        for n in range(n0, n1 + 1):
            tc = t0 + n * P
            hw = mask_half(T, (widths or {}).get(k['kepoi_name']))
            i0, i1 = np.searchsorted(t, [tc - hw, tc + hw])
            good[i0:i1] = False
    return good


def epoch_sums(t, y, seg, good, tc, T, f, hw=None):
    """One (real or pretend) transit: what it adds to the sums for the bump's height.
    Returns None when the data around it are too thin. Otherwise (M, v, n) with M 2x2 and v of length 2 for the
    two ramps (before, after), already weighted by this epoch's own noise."""
    ramp = T * (1 - f) / f
    htot = T / 2 + ramp
    half = htot + max(htot, PAD_MIN_D)
    hw = hw or T / 2 + margin(T)
    if hw >= htot:                                            # the ramps lie wholly inside the masked stretch
        return None
    i0, i1 = np.searchsorted(t, [tc - half, tc + half])
    x = t[i0:i1] - tc
    m = good[i0:i1] & (np.abs(x) > hw)
    if m.sum() < 40:
        return None
    x, yy, sg = x[m], y[i0:i1][m], seg[i0:i1][m]
    g = template(x, T, f)
    dt = 0.0204                                               # Kepler's long cadence, days
    need_ramp, need_base = 0.3 * (htot - hw) / dt, 0.3 * (half - htot) / dt
    for side in (x < 0, x > 0):
        if (side & (g > 0)).sum() < max(3, need_ramp) or (side & (g == 0)).sum() < max(8, need_base):
            return None
    cols = []
    for q in np.unique(sg):                                   # a baseline of its own for every unbroken stretch in the window
        k = sg == q
        span = x[k].max() - x[k].min() if k.sum() > 1 else 0.0
        for p in range((ORDER if span > 1.0 and k.sum() >= 15 else 1 if span > 0.4 and k.sum() >= 6 else 0) + 1):
            cols.append(np.where(k, (x / half) ** p, 0.0))
    Q, _ = np.linalg.qr(np.stack(cols, axis=1))
    G = np.stack([g * (x < 0), g * (x > 0)], axis=1)
    Gp, yp = G - Q @ (Q.T @ G), yy - Q @ (Q.T @ yy)
    M, v = Gp.T @ Gp, Gp.T @ yp
    one = np.ones(2)
    a = (one @ v) / max(one @ M @ one, 1e-30)
    r = yp - Gp @ (a * one)
    s2 = float(np.mean(r * r)) if len(r) > 5 else np.inf
    if not np.isfinite(s2) or s2 <= 0:
        return None
    return M / s2, v / s2, int((g > 0).sum())


def heights(t, y, seg, good, epochs, T, f, pick=None, hw=None):
    """The bump's height in ppm from all usable epochs together (same height at every transit), plus the two
    ramps on their own, each epoch's own height, and the number of epochs used."""
    M, v, each = np.zeros((2, 2)), np.zeros(2), []
    for j, tc in enumerate(epochs):
        if pick is not None and not pick[j]:
            continue
        s = epoch_sums(t, y, seg, good, tc, T, f, hw)
        if s is None:
            continue
        M += s[0]; v += s[1]
        one = np.ones(2)
        each.append(float(1e6 * (one @ s[1]) / max(one @ s[0] @ one, 1e-30)))
    if not each:
        return np.nan, (np.nan, np.nan), [], 0
    one = np.ones(2)
    a = 1e6 * (one @ v) / max(one @ M @ one, 1e-30)
    try:
        sides = 1e6 * np.linalg.solve(M + 1e-12 * np.eye(2) * np.trace(M), v)
    except np.linalg.LinAlgError:
        sides = np.array([np.nan, np.nan])
    return float(a), (float(sides[0]), float(sides[1])), each, len(each)


def robust(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    if len(v) < 8:
        return np.nan, np.nan
    med = np.median(v)
    return float(med), float(1.4826 * np.median(np.abs(v - med)))


def analyse(t, y, seg, kois, koi, inject=None):
    """Everything for one planet. inject=(ppm, f): add a pretend bump of that height and shape at every real transit first."""
    P, t0, T = num(koi['koi_period']), num(koi['koi_time0bk']), num(koi['koi_duration']) / 24
    widths = {k['kepoi_name']: dip_half_width(t, y, k, transit_mask(t, [o for o in kois if o['kepoi_name'] != k['kepoi_name']])) for k in kois}
    good = transit_mask(t, kois, widths)
    hw = mask_half(T, widths.get(koi['kepoi_name']))
    n0, n1 = int(np.ceil((t[0] - t0) / P)), int(np.floor((t[-1] - t0) / P))
    epochs = np.array([t0 + n * P for n in range(n0, n1 + 1)])
    if inject:
        y = y.copy()
        for tc in epochs:
            y += 1e-6 * inject[0] * template(t - tc, T, inject[1])
    dip = widths.get(koi['kepoi_name'])
    res = dict(epochs_in_data=len(epochs), per_f=[], mask_half_h=round(24 * hw, 2), dip_half_h=None if dip is None else round(24 * dip, 2),
               dip_wider=bool(dip is not None and dip + 1.0 / 24 > T / 2 + margin(T)))
    A, Z, Zc, SD = [], [], [], []
    for f in FS:
        a, sides, each, n = heights(t, y, seg, good, epochs, T, f, hw=hw)
        null = np.array([heights(t, y, seg, good, epochs + ph * P, T, f, hw=hw)[0] for ph in PHASES])
        med, sd = robust(null[1:])                    # the first comparison phase is kept out: it serves as the chance draw
        z = (a - med) / sd if sd and np.isfinite(a) else np.nan
        zc = (null[0] - med) / sd if sd and np.isfinite(null[0]) else np.nan
        res['per_f'].append(dict(f=float(f), bump_ppm=None if not np.isfinite(a) else round(a, 1), noise_ppm=None if not np.isfinite(sd) else round(sd, 1),
                                 centre_ppm=None if not np.isfinite(med) else round(med, 1), z=None if not np.isfinite(z) else round(z, 2),
                                 z_chance=None if not np.isfinite(zc) else round(zc, 2), epochs=n, before_ppm=None if not np.isfinite(sides[0]) else round(sides[0], 1),
                                 after_ppm=None if not np.isfinite(sides[1]) else round(sides[1], 1), each_ppm=[round(e, 1) for e in each],
                                 usable_phases=int(np.isfinite(null).sum())))
        A.append(a); Z.append(z); Zc.append(zc); SD.append(sd)
    Z, Zc = np.array(Z, float), np.array(Zc, float)
    if np.isfinite(Z).any():
        k = int(np.nanargmax(Z)); best = res['per_f'][k]
        res.update(f_best=float(FS[k]), z=float(Z[k]), bump_ppm=best['bump_ppm'], epochs=best['epochs'], before_ppm=best['before_ppm'], after_ppm=best['after_ppm'],
                   epochs_up=int(sum(e > 0 for e in best['each_ppm'])))
        ep_ok = [j for j, tc in enumerate(epochs) if epoch_sums(t, y, seg, good, tc, T, FS[k], hw) is not None]
        if len(ep_ok) >= 4:                                # earlier and later half of the transits, each on its own
            h = len(ep_ok) // 2
            for name, part in (('early_ppm', ep_ok[:h]), ('late_ppm', ep_ok[h:])):
                pick = np.zeros(len(epochs), bool); pick[part] = True
                res[name] = round(heights(t, y, seg, good, epochs, T, FS[k], pick, hw=hw)[0], 1)
    res['z_chance'] = float(np.nanmax(Zc)) if np.isfinite(Zc).any() else None
    return res


def run_planet(koi_name, cache='data', out='out', keep=False, plot=False, kois_all=None, inject=None, column='PDCSAP_FLUX'):
    t0 = time.time()
    table = kois_all if kois_all is not None else koi_table()
    koi = next((r for r in table if r['kepoi_name'] == koi_name), None)
    if koi is None:
        return dict(koi=koi_name, error='not in the Kepler list')
    os.makedirs(cache, exist_ok=True); os.makedirs(out, exist_ok=True)
    star = read_star(koi['kepid'], cache, keep, column)
    summ = dict(version=VERSION, flux=column, koi=koi_name, kepid=int(koi['kepid']), name=koi['kepler_name'], disposition=koi['koi_disposition'], period_d=num(koi['koi_period']),
                duration_h=num(koi['koi_duration']), depth_ppm=num(koi['koi_depth']), kepmag=num(koi['koi_kepmag']))
    if star is None:
        summ['error'] = 'no light curves found'
        return summ
    t, y, seg, nfiles, mb = star
    kois = [r for r in table if r['kepid'] == koi['kepid']]
    summ.update(files=nfiles, mb=round(mb, 1), points=int(len(t)), other_objects=len(kois) - 1)
    summ.update(analyse(t, y, seg, kois, koi, inject))
    if inject:
        summ['injected'] = dict(ppm=inject[0], f=inject[1])
    for f, key in ((0.3, 'noise_f03_ppm'), (0.5, 'noise_f05_ppm')):
        summ[key] = next((p['noise_ppm'] for p in summ['per_f'] if abs(p['f'] - f) < 1e-9), None)
    summ['seconds'] = round(time.time() - t0, 1)
    if not inject:                                       # a run with a pretend bump never replaces the real result
        with open(os.path.join(out, koi_name + '.json'), 'w') as fh:
            json.dump(summ, fh)
    if plot:
        if inject:
            P0, t00, T0 = num(koi['koi_period']), num(koi['koi_time0bk']), num(koi['koi_duration']) / 24
            y = y.copy()
            for n in range(int(np.ceil((t[0] - t00) / P0)), int(np.floor((t[-1] - t00) / P0)) + 1):
                y += 1e-6 * inject[0] * template(t - (t00 + n * P0), T0, inject[1])
        picture(t, y, seg, kois, koi, summ, os.path.join(out, koi_name + ('_fake' if inject else '') + '.png'))
    return summ


def folded(t, y, seg, kois, koi, f, width_d):
    """All transits laid on top of each other after each one's local baseline is taken out: (days from mid-transit, ppm)."""
    P, t0, T = num(koi['koi_period']), num(koi['koi_time0bk']), num(koi['koi_duration']) / 24
    widths = {k['kepoi_name']: dip_half_width(t, y, k, transit_mask(t, [o for o in kois if o['kepoi_name'] != k['kepoi_name']])) for k in kois}
    good = transit_mask(t, kois, widths)
    hw = mask_half(T, widths.get(koi['kepoi_name']))
    X, Y = [], []
    for n in range(int(np.ceil((t[0] - t0) / P)), int(np.floor((t[-1] - t0) / P)) + 1):
        tc = t0 + n * P
        ramp = T * (1 - f) / f; htot = T / 2 + ramp; half = htot + max(htot, PAD_MIN_D)
        i0, i1 = np.searchsorted(t, [tc - half, tc + half])
        x = t[i0:i1] - tc
        m = good[i0:i1] & (np.abs(x) > hw)
        if epoch_sums(t, y, seg, good, tc, T, f, hw) is None:
            continue
        xx, yy, sg = x[m], y[i0:i1][m], seg[i0:i1][m]
        base = np.abs(xx) > htot                                 # baseline from the stretches outside the bump only
        fit = np.zeros(len(xx))
        for q in np.unique(sg):
            k = sg == q
            kb = k & base
            if kb.sum() >= 6:
                c = np.polyfit(xx[kb], yy[kb], min(ORDER, 2 if (xx[kb].max() - xx[kb].min()) > 1 else 1))
                fit[k] = np.polyval(c, xx[k])
            else:
                fit[k] = np.nan
        ok = np.isfinite(fit)
        X.append(xx[ok]); Y.append(1e6 * (yy[ok] - fit[ok]))
    return (np.concatenate(X), np.concatenate(Y)) if X else (np.array([]), np.array([]))


def picture(t, y, seg, kois, koi, summ, path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    T = num(koi['koi_duration']) / 24
    f = summ.get('f_best') or 0.3
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    for ax, ff in zip(axes, (f, 0.3 if abs(f - 0.3) > 1e-9 else 0.5)):
        x, v = folded(t, y, seg, kois, koi, ff, None)
        ramp = T * (1 - ff) / ff; htot = T / 2 + ramp
        if len(x):
            nb = max(8, int(2 * (htot + max(htot, PAD_MIN_D)) / max(T / 2, 0.08)))
            edges = np.linspace(x.min(), x.max(), nb + 1); mid = 0.5 * (edges[1:] + edges[:-1])
            k = np.digitize(x, edges) - 1
            mean = np.array([np.mean(v[k == i]) if (k == i).sum() > 3 else np.nan for i in range(nb)])
            err = np.array([np.std(v[k == i]) / np.sqrt((k == i).sum()) if (k == i).sum() > 3 else np.nan for i in range(nb)])
            ax.plot(x, v, '.', ms=1.5, color='0.75', zorder=1)
            ax.errorbar(mid, mean, err, fmt='o', ms=3.5, color='#2a6fb0', lw=1, zorder=3, label='average of all transits')
            lim = np.nanpercentile(np.abs(mean), 95) * 2.5 if np.isfinite(mean).any() else 500
            ax.set_ylim(-max(lim, 60), max(lim, 60))
        pf = next((p for p in summ.get('per_f', []) if abs(p['f'] - ff) < 1e-9), None)
        if pf and pf.get('bump_ppm') is not None:
            xs = np.linspace(-htot * 1.6, htot * 1.6, 400)
            ax.plot(xs, pf['bump_ppm'] * template(xs, T, ff), '-', color='#c8572a', lw=1.6, zorder=2, label='fitted lane shape: %+.0f ppm' % pf['bump_ppm'])
        hwd = (summ.get('mask_half_h') or 24 * (T / 2 + margin(T))) / 24
        ax.axvspan(-hwd, hwd, color='0.9', zorder=0)
        ax.axhline(0, color='0.5', lw=0.6)
        ax.set_xlabel('days from mid-transit (grey: the transit itself, left out)'); ax.set_ylabel('ppm')
        ax.set_title('%s: swarm at %.2f of the planet\'s distance, score %s' % (summ['koi'], ff, pf.get('z') if pf else '-'), fontsize=9, loc='left')
        ax.legend(fontsize=7.5, frameon=False, loc='upper right')
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


def headline(s):
    row = {k: s.get(k) for k in FIELDS}
    for k in ('z', 'z_chance'):
        if isinstance(row.get(k), float):
            row[k] = round(row[k], 2)
    return row


def _job(a):
    try:
        return run_planet(a[0], cache=a[1], out=a[2], keep=a[3], kois_all=a[4], column=a[5] if len(a) > 5 else 'PDCSAP_FLUX')
    except Exception as e:
        return dict(koi=a[0], error='%s: %s' % (type(e).__name__, e))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('targets'); p.add_argument('--min-period', type=float, default=100.0); p.add_argument('--out', default='targets.txt')
    p = sub.add_parser('star'); p.add_argument('--koi', required=True); p.add_argument('--plot', action='store_true')
    p.add_argument('--cache', default='data'); p.add_argument('--out', default='out'); p.add_argument('--keep', action='store_true')
    p.add_argument('--flux', choices=['pdcsap', 'sap'], default='pdcsap')
    p.add_argument('--inject', metavar='PPM:F', help='add a pretend bump of this height and swarm distance at every transit first (a test of the tool)')
    p = sub.add_parser('batch'); p.add_argument('--list', required=True); p.add_argument('--workers', type=int, default=8)
    p.add_argument('--flux', choices=['pdcsap', 'sap'], default='pdcsap', help='pdcsap: the standard light curves, slow instrument drifts removed. sap: the less processed ones')
    p.add_argument('--cache', default='data'); p.add_argument('--out', default='out'); p.add_argument('--keep', action='store_true')
    p = sub.add_parser('report'); p.add_argument('--out', default='out')
    a = ap.parse_args()
    if a.cmd == 'targets':
        rows = [r for r in koi_table() if r['koi_disposition'] in ('CONFIRMED', 'CANDIDATE') and num(r['koi_period']) > a.min_period]
        rows.sort(key=lambda r: num(r['koi_period']))
        with open(a.out, 'w') as fh:
            fh.write('# Kepler planets and candidates with orbits longer than %g days (NASA Exoplanet Archive, cumulative list); shortest orbit first\n' % a.min_period)
            fh.writelines('%s\n' % r['kepoi_name'] for r in rows)
        print('%d planets and candidates on %d stars written to %s' % (len(rows), len({r['kepid'] for r in rows}), a.out))
    elif a.cmd == 'star':
        inj = tuple(float(x) for x in a.inject.split(':')) if a.inject else None
        s = run_planet(a.koi, a.cache, a.out, keep=a.keep, plot=a.plot, inject=inj, column='SAP_FLUX' if a.flux == 'sap' else 'PDCSAP_FLUX')
        print(json.dumps({k: v for k, v in s.items() if k != 'per_f'}, indent=1))
        for pf in s.get('per_f', []):
            print('   swarm at %.2f: bump %7s ppm, noise %6s ppm, score %6s (chance draw %6s), %s epochs; before %s, after %s; each epoch: %s' % (
                pf['f'], pf['bump_ppm'], pf['noise_ppm'], pf['z'], pf['z_chance'], pf['epochs'], pf['before_ppm'], pf['after_ppm'], pf['each_ppm']))
    elif a.cmd == 'batch':
        ids = [l.split()[0] for l in open(a.list) if l.strip() and not l.startswith('#')]
        os.makedirs(a.out, exist_ok=True); os.makedirs(a.cache, exist_ok=True)
        done = {f[:-5] for f in os.listdir(a.out) if f.endswith('.json')}
        todo = [i for i in ids if i not in done]
        table, t0, n = koi_table(), time.time(), 0
        csv_path = os.path.join(a.out, 'summary.csv')
        new = not os.path.exists(csv_path)
        with open(csv_path, 'a', newline='') as fh:
            wr = csv.DictWriter(fh, FIELDS, extrasaction='ignore')
            if new:
                wr.writeheader()
            for i0 in range(0, len(todo), 25 * a.workers):
                part = todo[i0:i0 + 25 * a.workers]
                with ProcessPoolExecutor(a.workers) as ex:
                    for fu in as_completed([ex.submit(_job, (i, a.cache, a.out, a.keep, table, 'SAP_FLUX' if a.flux == 'sap' else 'PDCSAP_FLUX')) for i in part]):
                        n += 1
                        wr.writerow(headline(fu.result())); fh.flush()
                        if n % 25 == 0 or n == len(todo):
                            el = time.time() - t0
                            print('%d/%d planets, %.0f s elapsed, about %.0f min left' % (n, len(todo), el, el / n * (len(todo) - n) / 60), flush=True)
    elif a.cmd == 'report':
        rows = list(csv.DictReader(open(os.path.join(a.out, 'summary.csv'))))
        ok = [r for r in rows if r['z'] not in ('', 'None')]
        z = np.array([float(r['z']) for r in ok]); zc = np.array([float(r['z_chance']) for r in ok if r['z_chance'] not in ('', 'None')])
        print('%d planets done: %d with a score, %d failed' % (len(rows), len(ok), sum(1 for r in rows if r['error'])))
        q = lambda v: ' / '.join('%.1f' % x for x in np.percentile(v, [50, 90, 99, 100]))
        print('score at the transits     (median / 90%% / 99%% / highest): %s' % q(z))
        print('score from chance alone   (median / 90%% / 99%% / highest): %s' % q(zc))
        for key, name in (('noise_f03_ppm', 'swarm at 0.3'), ('noise_f05_ppm', 'swarm at 0.5')):
            v = np.array([float(r[key]) for r in ok if r[key] not in ('', 'None')])
            print('noise of the bump height, %s: best %.0f, median %.0f ppm; %d planets at or below 100 ppm' % (name, v.min(), np.median(v), (v <= 100).sum()))


if __name__ == '__main__':
    main()
