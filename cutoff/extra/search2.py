#!/usr/bin/env python3
"""search2.py: the cliff search of patch.py with stricter rules for single images. Written on 16 November 2026 after
the first look at the Kepler patch, where the highest scores came from bad single images, not from cliffs.

    python extra/search2.py kepler_interim [--south-of 38.0]

What is thrown out before a star is fitted, image by image:
- any flagged pixel in the 5 x 5 box (patch.py only asked for a clean 3 x 3 core);
- images where the star does not look like a star: the 3 x 3 sum is not between 0.80 and 1.06 of the 5 x 5 sum, or
  far from that star's usual share;
- images with a raised sky: background more than six spreads above that star's usual background in that detector.
  This removes the band at 1.06 to 1.10 micrometres whenever the helium glow of the upper atmosphere is bright.

For five fixed cutoffs the depth and its own uncertainty are both kept. Output: out_patch_<name>/search2.csv.
"""
import csv, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import patch as P

FIXED = (0.87, 0.95, 1.00, 1.25, 1.40)
FIELDS = ['source_id', 'ra', 'dec', 'rp', 'g', 'bp', 'teff', 'logg', 'images', 'images_before_cuts', 'median_mjy', 'scatter_pct', 'join_pct', 'join_err_pct', 'best_cut_um',
          'best_cliff_pct', 'best_err_pct', 'best_z', 'si200_pct', 'si200_err_pct'] + ['cliff_%03d' % round(100 * c) for c in FIXED] + ['err_%03d' % round(100 * c) for c in FIXED] + [
          'f7_over_f5', 'visits', 'd1_change_pct', 'colour_change_pct', 'colour_change_err']
_G = {}
rob = lambda v: 1.4826 * np.median(abs(v - np.median(v)))


def init(name):
    import step, visits
    out = P.out_dir(name)
    _G['rows'] = np.load(os.path.join(out, 'rows.npy'), mmap_mode='r'); _G['img'] = np.load(os.path.join(out, 'images.npy'))
    _G['step'], _G['visits'] = step, visits


def clean(r, det):
    """Which images of one star to keep."""
    step = _G['step']
    w, f5, f3 = r['wave'].astype(float), r['f5'].astype(float), r['f3'].astype(float)
    k = np.isfinite(f5) & (f5 > 0) & (r['bad_core'] == 0) & (w >= step.RANGE[0]) & (w <= step.RANGE[1])
    n0 = int(k.sum())
    if n0 < 40:
        return k, n0
    k &= r['bad_ap'] == 0
    share = np.where(f5 > 0, f3 / np.where(f5 > 0, f5, 1), np.nan)
    m, s = np.nanmedian(share[k]), max(rob(share[k][np.isfinite(share[k])]), 0.01)
    k &= (share >= 0.80) & (share <= 1.06) & (abs(share - m) <= 4 * s)
    for d in (1, 2):
        kd = k & (det == d)
        if kd.sum() >= 8:
            b = r['bkg'][kd].astype(float)
            k &= ~((det == d) & (r['bkg'] > np.median(b) + 6 * max(rob(b), 0.01 * abs(np.median(b)))))
    return k, n0


def star(args):
    s_, a, b = args
    step, vis = _G['step'], _G['visits']
    r = _G['rows'][a:b]
    det, mjd = _G['img']['det'][r['img']], _G['img']['mjd'][r['img']]
    k, n0 = clean(r, det)
    if k.sum() < 40 or (det[k] == 1).sum() < 15 or (det[k] == 2).sum() < 15:
        return None
    w, f, d, t = r['wave'][k].astype(float), r['f5'][k].astype(float), det[k].astype(float), mjd[k]
    med = float(np.median(f))
    if not (3e3 <= med <= 140e3):
        return None
    try:
        o = step.fit(w, f, d); sc = step.scan(w, f, d); q = step.silicon_fit(w, f, d, 200)
    except Exception:
        return None
    free = (sc[:, 0] < step.JOIN_ZONE[0]) | (sc[:, 0] > step.JOIN_ZONE[1])
    with np.errstate(all='ignore'):
        z = np.where(free & (sc[:, 2] > 0), sc[:, 1] / sc[:, 2], -np.inf)
    i = int(np.argmax(z))
    fx = [int(np.argmin(abs(sc[:, 0] - c))) for c in FIXED]
    res = f / o['base'] / (1 + o['join'] * (d == 2)) - 1
    lab = vis.visits(t); lev = {}
    for v in np.unique(lab):
        for dd in (1, 2):
            kk = (lab == v) & (d == dd) & o['keep']
            if kk.sum() >= vis.MIN:
                lev[(v, dd)] = (np.median(res[kk]), 1.2533 * np.std(res[kk]) / np.sqrt(kk.sum()))
    vs = sorted(v for v in set(v for v, _ in lev) if (v, 1) in lev and (v, 2) in lev)
    c1 = cc = ce = float('nan')
    best = None
    for a_, b_ in zip(vs[:-1], vs[1:]):
        x1 = lev[(b_, 1)][0] - lev[(a_, 1)][0]; x2 = lev[(b_, 2)][0] - lev[(a_, 2)][0]
        e = float(np.sqrt(lev[(b_, 1)][1] ** 2 + lev[(a_, 1)][1] ** 2 + lev[(b_, 2)][1] ** 2 + lev[(a_, 2)][1] ** 2))
        if e > 0 and (best is None or abs(x1 - x2) / e > best[3]):
            best = (x1, x1 - x2, e, abs(x1 - x2) / e)
    if best:
        c1, cc, ce = 100 * best[0], 100 * best[1], 100 * best[2]
    return ([s_, int(k.sum()), n0, round(med / 1e3, 3), round(100 * o['rms'], 2), round(100 * o['join'], 2), round(100 * o['join_err'], 2), float(sc[i, 0]), round(100 * float(sc[i, 1]), 2),
             round(100 * float(sc[i, 2]), 2), round(float(z[i]), 2), round(100 * q['cliff'], 2), round(100 * q['cliff_err'], 2)] + [round(100 * float(sc[j, 1]), 2) for j in fx] + [
             round(100 * float(sc[j, 2]), 2) for j in fx] + [round(float(np.nanmedian(r['f7'][k] / f)), 3), len(vs), round(c1, 2), round(cc, 2), round(ce, 2)])


def main():
    from multiprocessing import Pool
    name = sys.argv[1]
    south = float(sys.argv[sys.argv.index('--south-of') + 1]) if '--south-of' in sys.argv else None
    out = P.out_dir(name); cat = P.load_catalogue(name)
    rows = np.load(os.path.join(out, 'rows.npy'), mmap_mode='r')
    stars, first = np.unique(rows['star'], return_index=True); last = np.append(first[1:], len(rows))
    jobs = [(int(s), int(a), int(b)) for s, a, b in zip(stars, first, last) if b - a >= 40 and (south is None or cat['dec'][s] <= south)]
    t0 = time.time()
    with Pool(6, initializer=init, initargs=(name,)) as pool:
        res = [r for r in pool.imap_unordered(star, jobs, chunksize=200) if r is not None]
    res.sort(key=lambda r: -r[10])
    with open(os.path.join(out, 'search2.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(FIELDS)
        for r in res:
            i = r[0]
            w.writerow([cat['source_id'][i], round(float(cat['ra'][i]), 6), round(float(cat['dec'][i]), 6), round(float(cat['phot_rp_mean_mag'][i]), 3), round(float(cat['phot_g_mean_mag'][i]), 3),
                        round(float(cat['phot_bp_mean_mag'][i]), 3), cat['teff_gspphot'][i], cat['logg_gspphot'][i]] + r[1:])
    z = np.array([r[10] for r in res]); z = z[np.isfinite(z)]
    cut = np.array([r[1] / max(r[2], 1) for r in res])
    print('%d stars tried, %d searched in %.0f s. Images kept after the stricter rules: %.0f%% at the median. Score of the strongest cliff: median %.1f, 99%% below %.1f, highest %.1f; %d at 6 or more, %d at 8 or more' % (
        len(jobs), len(res), time.time() - t0, 100 * np.median(cut), np.median(z), np.percentile(z, 99), z.max(), (z >= 6).sum(), (z >= 8).sum()))


if __name__ == '__main__':
    main()
