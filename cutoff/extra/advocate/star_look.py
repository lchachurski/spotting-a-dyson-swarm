#!/usr/bin/env python3
"""star_look.py: one star of a patch, image by image around a cutoff, and the same measure in stars like it (test 09 of idea 3).

    cd cutoff && ../flarestack/.venv/bin/python -B extra/advocate/star_look.py kepler 2080277241006333568 1.495

Reads single stars from rows.npy by memory map (never the whole file). Writes nothing.

What it prints:
1. what the saved tables say about the star (Gaia columns of the star list, the search's own numbers);
2. its images from 0.15 um below to 0.14 um above the cutoff, sorted by wavelength: flux in the 5-pixel box, the 3-pixel core,
   the 7-pixel box, the share of the central pixel, the place on the detector, the visit;
3. the jump at the cutoff without any fit, visit by visit, in the three boxes;
4. the same jump in other stars: of its colour, of its colour and brightness, and in all bright stars whatever their colour
   (a jump made by the detector near its overflow would show there).
"""
import csv, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import patch as P
import search2, visits as V

name, sid, cut = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
search2.init(name)
ROWS, IMG = search2._G['rows'], search2._G['img']
out = P.out_dir(name)
z = np.load(os.path.join(out, 'search3.npz'))
g = np.load(os.path.join(out, 'search6_groups.npz'))


def span(star):
    """First and last row of a star in rows.npy, by bisection on the memory map (the file is sorted by star)."""
    col = ROWS['star']
    lo, hi = 0, len(col)
    while lo < hi:
        m = (lo + hi) // 2
        if int(col[m]) < star: lo = m + 1
        else: hi = m
    a = lo; hi = len(col)
    while lo < hi:
        m = (lo + hi) // 2
        if int(col[m]) <= star: lo = m + 1
        else: hi = m
    return a, lo


def get(star):
    a, b = span(star)
    r = np.array(ROWS[a:b])
    det, mjd = IMG['det'][r['img']], IMG['mjd'][r['img']]
    k, _ = search2.clean(r, det)
    return r, det, mjd, k


E = (cut - 0.11, cut - 0.055, cut, cut + 0.055, cut + 0.11)


def jump(w, f, d):
    """The jump at the cutoff beyond the local slope, percent: four bins of 0.055 um in detector 2, medians of the log flux;
    (bin 3 - bin 2) minus the mean of the two neighbouring differences. Positive: dimmer on the blue side, as a cliff."""
    m = []
    for a, b in zip(E[:-1], E[1:]):
        k = (w >= a) & (w < b) & (d == 2)
        if k.sum() < 2:
            return np.nan
        m.append(np.log(np.median(f[k])))
    return 100 * ((m[2] - m[1]) - 0.5 * ((m[1] - m[0]) + (m[3] - m[2])))


def plain(w, f, d, lo=0.075, hi=0.105):
    """Median flux just below and just above the cutoff, and their ratio in percent."""
    a = (w >= cut - lo) & (w < cut) & (d == 2); b = (w >= cut) & (w < cut + hi) & (d == 2)
    if a.sum() < 2 or b.sum() < 2:
        return np.nan, np.nan, np.nan, 0, 0
    fa, fb = np.median(f[a]), np.median(f[b])
    return fa, fb, 100 * (fb / fa - 1), int(a.sum()), int(b.sum())


i = int(np.where(z['source_id'] == sid)[0][0]); star = int(z['star'][i])
col = z['bp'] - z['rp']
print('1. THE STAR in the saved tables')
for r in csv.DictReader(open(os.path.join(os.path.dirname(out), 'data_catalogs', 'stars_%s.csv' % name))):
    if int(r['source_id']) == sid:
        print('   star list (Gaia DR3): ' + ', '.join('%s %s' % (k, v) for k, v in r.items()))
        break
for f_, label in (('vari_%s.csv', 'Gaia table of variable stars'), ('hot_%s.csv', 'Gaia hot-star module')):
    hit = [r for r in csv.DictReader(open(os.path.join(os.path.dirname(out), 'data_catalogs', f_ % name))) if int(r['source_id']) == sid]
    print('   %s: %s' % (label, hit[0] if hit else 'not listed'))
print('   search3.npz: colour BP-RP %.2f, %d images (%d before the cuts), median %.1f mJy, scatter %.2f%%, join %.2f +- %.2f%%, 7x7 over 5x5 %.3f, visits %d'
      % (col[i], z['images'][i], z['images_before'][i], z['mjy'][i], z['scatter'][i], 100 * z['join'][i] if abs(z['join'][i]) < 1 else z['join'][i], 100 * z['join_err'][i] if abs(z['join_err'][i]) < 1 else z['join_err'][i], z['f75'][i], z['visits'][i]))
grid = z['grid']; dep = z['depth'][i]; err = z['err'][i]
jj = [j for j in range(len(grid)) if 1.35 <= grid[j] <= 1.57]
print('   fitted cliff by trial cutoff (percent, with its own uncertainty): ' + '  '.join('%.2f: %+.1f+-%.1f' % (grid[j], dep[j] if abs(dep[j]) > 1 else 100 * dep[j], err[j] if err[j] > 0.2 else 100 * err[j]) for j in jj if np.isfinite(dep[j])))

r, det, mjd, k = get(star)
lab = V.visits(mjd)
w = r['wave'].astype(float); f5 = r['f5'].astype(float) / 1e3; f3 = r['f3'].astype(float) / 1e3; f7 = r['f7'].astype(float) / 1e3
print('\n2. ITS IMAGES from %.2f to %.2f um (kept by the search: k=1), sorted by wavelength; fluxes in mJy' % (cut - 0.15, cut + 0.14))
print('   wave    det visit  mjd        f5     f3     f7    f3/f5  f7/f5  centre px  x     y     bad5 k')
o = np.argsort(w)
for q in o:
    if cut - 0.15 <= w[q] <= cut + 0.14:
        print('   %.4f  %d   %d    %.2f  %6.1f %6.1f %6.1f  %.3f  %.3f   %.3f    %4d  %4d   %d    %d' % (w[q], det[q], lab[q], mjd[q], f5[q], f3[q], f7[q], f3[q] / f5[q], f7[q] / f5[q], r['peak'][q] / 200, r['x'][q], r['y'][q], r['bad_ap'][q], k[q]))

print('\n3. THE JUMP AT %.3f um WITHOUT A FIT, images kept by the search' % cut)
for label, ff in (('5-pixel box', f5), ('3-pixel core', f3), ('7-pixel box', f7)):
    fa, fb, pc, na, nb = plain(w[k], ff[k], det[k])
    print('   %-13s all visits: %.1f mJy below (%d images), %.1f above (%d): %+.1f%%; beyond the local slope %+.1f%%' % (label, fa, na, fb, nb, pc, jump(w[k], ff[k], det[k])))
    for v in np.unique(lab):
        kv = k & (lab == v)
        fa, fb, pc, na, nb = plain(w[kv], ff[kv], det[kv])
        print('      visit %d (MJD %.0f to %.0f): %.1f below (%d), %.1f above (%d): %+.1f%%' % (v, mjd[lab == v].min(), mjd[lab == v].max(), fa, na, fb, nb, pc))
# where on the detector, and when
a = k & (det == 2) & (w >= cut - 0.075) & (w < cut); b = k & (det == 2) & (w >= cut) & (w < cut + 0.105)
print('   place on the detector: below the cutoff x %d to %d, y %d to %d; above x %d to %d, y %d to %d' % (r['x'][a].min(), r['x'][a].max(), r['y'][a].min(), r['y'][a].max(), r['x'][b].min(), r['x'][b].max(), r['y'][b].min(), r['y'][b].max()))
print('   share of the central pixel: below %.3f, above %.3f; 3x3 over 5x5: below %.3f, above %.3f; sky per pixel: below %.3f, above %.3f'
      % (np.median(r['peak'][a]) / 200, np.median(r['peak'][b]) / 200, np.median(f3[a] / f5[a]), np.median(f3[b] / f5[b]), np.median(r['bkg'][a]), np.median(r['bkg'][b])))
jS = jump(w[k], f5[k], det[k])

print('\n4. THE SAME JUMP IN OTHER STARS of the patch (judged stars; 5-pixel box)')
c2 = dict(zip(z['star'].tolist(), col.tolist())); m2 = dict(zip(z['star'].tolist(), z['mjy'].tolist()))
judged = [s for s in g['judged_star'].tolist() if s != star]
rng = np.random.default_rng(5)


def sample(cond, cap, label):
    cand = [s for s in judged if cond(s)]
    rng.shuffle(cand)
    res = []
    for s in cand[:cap]:
        r_, d_, t_, k_ = get(s)
        res.append(jump(r_['wave'][k_].astype(float), r_['f5'][k_].astype(float), d_[k_]))
    res = np.array(res); res = res[np.isfinite(res)]
    med = np.median(res); sp = 1.4826 * np.median(abs(res - med))
    print('   %s: %d stars measured (of %d); median %+.1f%%, robust spread %.1f%%, highest %+.1f%%; at or above the star\'s %+.1f%%: %d; the star is %.1f spreads above the median'
          % (label, len(res), len(cand), med, sp, res.max(), jS, int((res >= jS).sum()), (jS - med) / sp))
    return res


sample(lambda s: abs(c2[s] - col[i]) <= 0.10 and 20 <= m2[s] <= 90, 3000, 'colour within 0.10, 20 to 90 mJy')
sample(lambda s: abs(c2[s] - col[i]) <= 0.10 and 60 <= m2[s] <= 90, 3000, 'colour within 0.10, 60 to 90 mJy')
sample(lambda s: abs(c2[s] - col[i]) <= 0.30 and 70 <= m2[s] <= 90, 3000, 'colour within 0.30, 70 to 90 mJy')
sample(lambda s: 75 <= m2[s] <= 90, 3000, 'any colour, 75 to 90 mJy (the brightest judged)')
