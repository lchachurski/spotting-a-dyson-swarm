#!/usr/bin/env python3
"""step.py: look for a cliff in a star's SPHEREx spectrum, and say how small a cliff could have been seen.

Reads the tables written by spectra.py (one row per image: wavelength, brightness).

    python step.py out_pilot                      # every star in the folder: table step.csv and a summary
    python step.py out_pilot --plot               # also one picture per star in out_pilot/pictures/
    python step.py out_pilot --inject 0.05:0.95   # first hide 5% of the light bluer than 0.95 micrometres, then search

What is fitted, for each trial cutoff wavelength:

    brightness = smooth curve x (1 + join, for images from detector 2) x (1 - cliff, for wavelengths bluer than the cutoff)

- smooth curve: a polynomial of order 4 in the logarithm of the wavelength, 0.76 to 1.63 micrometres. A star's own
  spectrum at this resolution is smooth apart from a few broad bands.
- join: detectors 1 and 2 meet at 1.10 to 1.13 micrometres and do not agree perfectly. The offset is left free, so
  it cannot pose as a cliff. The price: a sharp cliff between about 1.07 and 1.15 micrometres cannot be told from the
  join in one star alone. There the join itself is the measurement, compared with the join of ordinary stars.
- cliff: positive means the blue side is dimmer than the smooth curve says, which is what a swarm of panels that are
  see-through beyond their cutoff would do.

The uncertainty of each number comes from the scatter of the images around the fit, not from the listed errors,
because plain aperture sums on 6 arcsecond pixels scatter by 1 to 2% however bright the star.
"""
import argparse, csv, glob, json, os
import numpy as np

GRID = np.round(np.arange(0.82, 1.561, 0.01), 3)
# absorption coefficient of silicon at 300 K, per centimetre (Green and Keevers 1995, as tabulated at pveducation.org)
SI_NM = np.array([700, 750, 800, 850, 900, 950, 1000, 1050, 1100, 1150, 1200.0])
SI_CM = np.array([1.90e3, 1.30e3, 8.50e2, 5.35e2, 3.06e2, 1.57e2, 6.40e1, 1.63e1, 3.50, 6.80e-1, 2.20e-2])


def silicon(w_um, thick_um):
    """Share of light a sheet of silicon of this thickness absorbs in one pass, at wavelength w (micrometres)."""
    a = np.exp(np.interp(np.asarray(w_um) * 1000.0, SI_NM, np.log(SI_CM)))
    return 1.0 - np.exp(-a * thick_um * 1e-4)

JOIN_ZONE = (1.07, 1.15)
ORDER = 4
RANGE = (0.76, 1.63)


def load(path, ap='f5_ujy'):
    rows = list(csv.DictReader(open(path)))
    g = lambda k: np.array([float(r[k]) if r[k] not in ('', 'nan') else np.nan for r in rows])
    w, f, det, mjd, bad = g('wave_um'), g(ap), g('det'), g('mjd'), g('bad_core')
    k = np.isfinite(f) & (f > 0) & (bad == 0) & (w >= RANGE[0]) & (w <= RANGE[1])
    return w[k], f[k], det[k], mjd[k]


def fit(w, f, det, cut=None, order=ORDER, join=True, clip=4.0, shape=None):
    """Least squares with outlier rejection. Returns the cliff depth, its uncertainty, the join, its uncertainty, the scatter, and the model.
    shape: instead of a sharp step at `cut`, an edge of any form: the share of the blocked light at each wavelength (1 = fully blocked)."""
    med = np.median(f)
    y = f / med
    x = (np.log(w) - np.log(1.1)) / 0.4
    cols = [x ** i for i in range(order + 1)]
    names = ['p%d' % i for i in range(order + 1)]
    if join:
        cols.append((det == 2).astype(float)); names.append('join')
    if shape is not None:
        cols.append(np.asarray(shape, float)); names.append('cliff'); cut = 0.90
    elif cut is not None:
        cols.append((w < cut).astype(float)); names.append('cliff')
    A = np.array(cols).T
    keep = np.ones(len(y), bool)
    for _ in range(4):
        c, *_ = np.linalg.lstsq(A[keep], y[keep], rcond=None)
        r = y - A @ c
        s = 1.4826 * np.median(abs(r[keep] - np.median(r[keep])))
        new = abs(r) < clip * max(s, 1e-6)
        if (new == keep).all():
            break
        keep = new
    dof = max(keep.sum() - A.shape[1], 1)
    rms = float(np.sqrt(np.sum(r[keep] ** 2) / dof))
    cov = np.linalg.pinv(A[keep].T @ A[keep]) * rms ** 2
    out = {'rms': rms, 'n': int(keep.sum()), 'coef': c, 'med': med, 'keep': keep}
    base = sum(c[i] * x ** i for i in range(order + 1))
    out['base'] = base * med
    if join:
        j = names.index('join'); out['join'], out['join_err'] = float(c[j]), float(np.sqrt(cov[j, j]))
    if cut is not None:
        j = names.index('cliff')
        level = float(np.interp(np.log(cut), np.log(w[np.argsort(w)]), base[np.argsort(w)]))
        out['cliff'], out['cliff_err'] = float(-c[j] / level), float(np.sqrt(cov[j, j]) / level)
        out['n_blue'], out['n_red'] = int(((w < cut) & keep).sum()), int(((w >= cut) & keep).sum())
    return out


def silicon_fit(w, f, det, thick_um):
    """Depth of an edge shaped like a silicon sheet of this thickness: the share of the light blocked where the sheet is fully opaque."""
    t = silicon(w, thick_um)
    return fit(w, f, det, shape=t / silicon(0.76, thick_um))


BIN = 0.012      # micrometres: width of the wavelength bins of the reference


def reference(tables, leave_out=None):
    """What ordinary stars have in common after their own smooth curves are divided out: the median leftover in each
    wavelength bin of each detector. Shared stellar lines and shared flaws of the calibration both end up here.
    tables: {name: (w, f, det, mjd)}. The star `leave_out` does not take part, so a star is never compared with itself."""
    ws, rs, ds = [], [], []
    for name, (w, f, det, mjd) in tables.items():
        if name == leave_out or len(w) < 40:
            continue
        o = fit(w, f, det)
        ws.append(w); rs.append(f / o['base'] / (1 + o['join'] * (det == 2)) - 1); ds.append(det)
    w, r, d = np.concatenate(ws), np.concatenate(rs), np.concatenate(ds)
    edges = np.arange(RANGE[0], RANGE[1] + BIN, BIN)
    ref = {}
    for det in (1, 2):
        k = d == det
        idx = np.digitize(w[k], edges)
        ref[det] = np.array([np.median(r[k][idx == i]) if (idx == i).sum() >= 8 else np.nan for i in range(1, len(edges))])
    return edges, ref


def divide(w, f, det, ref):
    """Divide a star's measurements by the reference. Measurements in bins the reference does not cover are dropped."""
    edges, table = ref
    idx = np.clip(np.digitize(w, edges) - 1, 0, len(edges) - 2)
    r = np.where(det == 1, table[1][idx], table[2][idx])
    k = np.isfinite(r)
    return k, f / (1 + np.where(k, r, 0.0))


def scan(w, f, det):
    """The cliff depth and its uncertainty at every trial cutoff."""
    res = []
    for cut in GRID:
        o = fit(w, f, det, cut)
        res.append((cut, o['cliff'], o['cliff_err'], o['n_blue'], o['n_red']))
    return np.array(res)


def inject(w, f, depth, cut, soft=0.0):
    """Hide a share `depth` of the light bluer than `cut`. soft > 0 makes the edge a ramp of that width (micrometres)."""
    if soft <= 0:
        return f * np.where(w < cut, 1 - depth, 1.0)
    return f * (1 - depth * np.clip((cut + soft / 2 - w) / soft, 0, 1))


def one(path, ap='f5_ujy', inj=None, ref=None, si=None):
    w, f, det, mjd = load(path, ap)
    if len(w) < 40 or (det == 1).sum() < 15 or (det == 2).sum() < 15:
        return None
    if inj:
        f = inject(w, f, *inj) if not si else f * (1 - inj[0] * silicon(w, si) / silicon(0.76, si))
    if ref is not None:
        k, f = divide(w, f, det, ref)
        w, f, det, mjd = w[k], f[k], det[k], mjd[k]
    o = fit(w, f, det)
    s = scan(w, f, det)
    free = (s[:, 0] < JOIN_ZONE[0]) | (s[:, 0] > JOIN_ZONE[1])
    z = s[:, 1] / s[:, 2]
    i = int(np.argmax(np.where(free, z, -np.inf)))
    sil = {}
    for d in (20, 200):
        q = silicon_fit(w, f, det, d)
        sil['si%d_pct' % d], sil['si%d_err_pct' % d] = round(100 * q['cliff'], 2), round(100 * q['cliff_err'], 2)
    return {**sil, 'name': os.path.basename(path)[:-4], 'images': len(w), 'median_mjy': round(float(np.median(f)) / 1e3, 3), 'scatter_pct': round(100 * o['rms'], 2),
            'join_pct': round(100 * o['join'], 2), 'join_err_pct': round(100 * o['join_err'], 2), 'best_cut_um': float(s[i, 0]), 'best_cliff_pct': round(100 * s[i, 1], 2),
            'best_err_pct': round(100 * s[i, 2], 2), 'best_z': round(float(z[i]), 2), 'typical_err_pct': round(100 * float(np.median(s[free, 2])), 2),
            '_scan': s, '_data': (w, f, det, mjd), '_fit': o}


def picture(r, out):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    w, f, det, mjd = r['_data']; o = r['_fit']; s = r['_scan']
    fig, ax = plt.subplots(2, 1, figsize=(9, 7), sharex=True)
    for d, col, lab in ((1, '#1f6fb4', 'detector 1'), (2, '#c8601a', 'detector 2')):
        k = det == d
        ax[0].plot(w[k], f[k] / 1e3, '.', color=col, ms=5, label=lab)
    i = np.argsort(w)
    ax[0].plot(w[i], o['base'][i] / 1e3, '-', color='0.3', lw=1, label='smooth curve')
    ax[0].set_ylabel('brightness (mJy)'); ax[0].legend(frameon=False, fontsize=8)
    ax[0].set_title('%s: %d images, scatter %.1f%%, join %+.1f%%' % (r['name'], r['images'], r['scatter_pct'], r['join_pct']), fontsize=10)
    ax[1].axhline(0, color='0.6', lw=0.8)
    ax[1].fill_between(s[:, 0], -100 * s[:, 2], 100 * s[:, 2], color='0.85', lw=0)
    ax[1].plot(s[:, 0], 100 * s[:, 1], '-', color='#333333', lw=1.2)
    ax[1].axvspan(*JOIN_ZONE, color='#f3e2c6', lw=0)
    ax[1].set_ylabel('cliff depth (%)'); ax[1].set_xlabel('trial cutoff wavelength (micrometres)')
    fig.tight_layout()
    os.makedirs(os.path.join(out, 'pictures'), exist_ok=True)
    fig.savefig(os.path.join(out, 'pictures', r['name'] + '.png'), dpi=110); plt.close(fig)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('out'); ap.add_argument('--aperture', default='f5_ujy'); ap.add_argument('--plot', action='store_true')
    ap.add_argument('--inject', help='depth:cutoff[:width], for example 0.05:0.95')
    ap.add_argument('--inject-silicon', type=float, help='with --inject DEPTH:0, give the fake edge the shape of a silicon sheet this many micrometres thick')
    ap.add_argument('--relative', action='store_true', help='divide each star by what the other stars have in common before searching')
    ap.add_argument('--faintest', type=float, default=0.0, help='leave out stars fainter than this many mJy')
    ap.add_argument('--brightest', type=float, default=1e9, help='leave out stars brighter than this many mJy')
    a = ap.parse_args()
    inj = tuple(float(v) for v in a.inject.split(':')) if a.inject else None
    paths = [p for p in sorted(glob.glob(os.path.join(a.out, '*.csv'))) if os.path.basename(p) not in ('step.csv', 'step_relative.csv')]
    tables = {}
    for p in paths:
        t = load(p, a.aperture)
        if len(t[0]) >= 40 and (t[2] == 1).sum() >= 15 and (t[2] == 2).sum() >= 15 and a.faintest <= np.median(t[1]) / 1e3 <= a.brightest:
            tables[os.path.basename(p)[:-4]] = t
    res = []
    for p in paths:
        name = os.path.basename(p)[:-4]
        if name not in tables:
            print('%-22s left out (too few usable images, or outside the brightness range)' % name); continue
        r = one(p, a.aperture, inj, reference(tables, leave_out=name) if a.relative else None, a.inject_silicon)
        if r is None:
            print('%-22s too few images' % os.path.basename(p)[:-4]); continue
        res.append(r)
        if a.plot:
            picture(r, a.out)
    keys = [k for k in res[0] if not k.startswith('_')]
    if not inj:
        with open(os.path.join(a.out, 'step_relative.csv' if a.relative else 'step.csv'), 'w', newline='') as fh:
            wr = csv.DictWriter(fh, keys); wr.writeheader(); wr.writerows([{k: r[k] for k in keys} for r in res])
    print('%-20s %6s %9s %8s %8s %6s | strongest cliff away from the join: %6s %7s %6s %5s' % ('star', 'images', 'mJy', 'scatter%', 'join%', '+-', 'at um', 'depth%', '+-', 'score'))
    for r in res:
        print('%-20s %6d %9.2f %8.2f %+8.2f %6.2f | %39.2f %+7.2f %6.2f %5.1f' % (r['name'], r['images'], r['median_mjy'], r['scatter_pct'], r['join_pct'], r['join_err_pct'],
                                                                              r['best_cut_um'], r['best_cliff_pct'], r['best_err_pct'], r['best_z']))
    S = np.array([r['_scan'][:, 1] for r in res]); E = np.array([r['_scan'][:, 2] for r in res])
    print('\nall %d stars, by trial cutoff: median cliff depth, scatter from star to star, typical uncertainty in one star (all in %%)' % len(res))
    for j, cut in enumerate(GRID):
        if round((cut - GRID[0]) * 100) % 5 == 0:
            v = 100 * S[:, j]
            print('   %.2f um: median %+5.2f   star-to-star %5.2f   one star %5.2f%s' % (cut, np.median(v), 1.4826 * np.median(abs(v - np.median(v))), 100 * np.median(E[:, j]),
                                                                                    '   (join zone)' if JOIN_ZONE[0] <= cut <= JOIN_ZONE[1] else ''))
    for d in (20, 200):
        v = np.array([r['si%d_pct' % d] for r in res]); e = np.array([r['si%d_err_pct' % d] for r in res])
        print('edge shaped like a %3d micrometre silicon sheet: median depth %+5.2f%%, star-to-star %5.2f%%, one star %5.2f%%, range %+.1f to %+.1f' % (
            d, np.median(v), 1.4826 * np.median(abs(v - np.median(v))), np.median(e), v.min(), v.max()))
    z = np.array([r['best_z'] for r in res])
    print('strongest cliff away from the join, score: median %.1f, highest %.1f' % (np.median(z), z.max()))
    j = np.array([r['join_pct'] for r in res])
    print('\njoin between the detectors: median %+.2f%%, star-to-star scatter %.2f%% (robust), full range %+.2f to %+.2f' % (np.median(j), 1.4826 * np.median(abs(j - np.median(j))), j.min(), j.max()))


if __name__ == '__main__':
    main()
