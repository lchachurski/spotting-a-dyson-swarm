#!/usr/bin/env python3
"""star_ratio.py: one star's whole spectrum divided by the middle spectrum of stars of its colour, and the stars of its
colour with the highest jump at a cutoff (test 09 of idea 3).

    cd cutoff && ../flarestack/.venv/bin/python -B extra/advocate/star_ratio.py kepler 2080277241006333568 1.495

Reads single stars from rows.npy by memory map. Writes nothing.
"""
import csv, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import patch as P
import search2

name, sid, cut = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
search2.init(name)
ROWS, IMG = search2._G['rows'], search2._G['img']
out = P.out_dir(name)
z = np.load(os.path.join(out, 'search3.npz')); g = np.load(os.path.join(out, 'search6_groups.npz'))
col = z['bp'] - z['rp']
BIN = 0.03
EDGES = np.arange(0.76, 1.63 + 1e-9, BIN)


def span(star):
    c = ROWS['star']; lo, hi = 0, len(c)
    while lo < hi:
        m = (lo + hi) // 2
        if int(c[m]) < star: lo = m + 1
        else: hi = m
    a = lo; hi = len(c)
    while lo < hi:
        m = (lo + hi) // 2
        if int(c[m]) <= star: lo = m + 1
        else: hi = m
    return a, lo


def get(star):
    a, b = span(star)
    r = np.array(ROWS[a:b]); det = IMG['det'][r['img']]
    k, _ = search2.clean(r, det)
    return r['wave'][k].astype(float), r['f5'][k].astype(float), det[k]


def binned(w, f, d):
    """Median flux in bins of 0.03 um, detector by detector (the two detectors overlap near 1.1 um), over the median of the whole star."""
    o = np.full((2, len(EDGES) - 1), np.nan); m = np.median(f)
    for dd in (1, 2):
        for b in range(len(EDGES) - 1):
            k = (d == dd) & (w >= EDGES[b]) & (w < EDGES[b + 1])
            if k.sum() >= 2:
                o[dd - 1, b] = np.median(f[k]) / m
    return o


E = (cut - 0.11, cut - 0.055, cut, cut + 0.055, cut + 0.11)


def jump(w, f, d):
    m = []
    for a, b in zip(E[:-1], E[1:]):
        k = (w >= a) & (w < b) & (d == 2)
        if k.sum() < 2:
            return np.nan
        m.append(np.log(np.median(f[k])))
    return 100 * ((m[2] - m[1]) - 0.5 * ((m[1] - m[0]) + (m[3] - m[2])))


i = int(np.where(z['source_id'] == sid)[0][0]); star = int(z['star'][i])
grid = z['grid']
print('fitted cliff of the star by trial cutoff, percent (search3.npz):')
print('   ' + '  '.join('%.2f:%+.1f' % (grid[j], 100 * z['depth'][i][j]) for j in range(len(grid)) if np.isfinite(z['depth'][i][j])))
c2 = dict(zip(z['star'].tolist(), col.tolist())); m2 = dict(zip(z['star'].tolist(), z['mjy'].tolist())); s2 = dict(zip(z['star'].tolist(), z['source_id'].tolist()))
# is it a hot star behind dust? hot stars would then show a step near this cutoff, as they do near 0.86 um
hot = set(g['hot_star'].tolist()); hi = np.array([k for k, s in enumerate(z['star'].tolist()) if s in hot])
jc = int(np.argmin(abs(grid - round(cut - 0.005, 2)))); j86 = int(np.argmin(abs(grid - 0.86)))
dh = 100 * z['depth'][hi]
print('\nhot stars of the patch (%d, by colour or by Gaia\'s class): fitted cliff at %.2f um: middle %+.1f%%, 8%% or more in %.1f%% of them; at 0.86 um: middle %+.1f%%, 5%% or more in %.0f%%'
      % (len(hi), grid[jc], np.nanmedian(dh[:, jc]), 100 * np.nanmean(dh[:, jc] >= 8), np.nanmedian(dh[:, j86]), 100 * np.nanmean(dh[:, j86] >= 5)))
judged = [s for s in g['judged_star'].tolist() if s != star and abs(c2[s] - col[i]) <= 0.10 and 20 <= m2[s] <= 90]
rng = np.random.default_rng(5); rng.shuffle(judged)
B = []; J = []
for s in judged[:3000]:
    w, f, d = get(s)
    B.append(binned(w, f, d)); J.append(jump(w, f, d))
B = np.array(B); J = np.array(J)
ref = np.nanmedian(B, axis=0); lo = np.nanpercentile(B, 16, axis=0); hi = np.nanpercentile(B, 84, axis=0)
w, f, d = get(star); mine = binned(w, f, d)
print('\nthe star over the middle of %d stars of its colour (within 0.10, 20 to 90 mJy), bins of %.2f um; each spectrum divided by its own median first' % (len(B), BIN))
print('   bin (um)      det  star   stars like it (middle, 16% to 84%)   star over middle')
for dd in (0, 1):
    for b in range(len(EDGES) - 1):
        if np.isfinite(mine[dd, b]) and np.isfinite(ref[dd, b]):
            print('   %.2f to %.2f   %d   %.3f   %.3f  (%.3f to %.3f)              %+.1f%%' % (EDGES[b], EDGES[b + 1], dd + 1, mine[dd, b], ref[dd, b], lo[dd, b], hi[dd, b], 100 * (mine[dd, b] / ref[dd, b] - 1)))
# the stars like it with the highest jump
print('\nthe stars of its colour with the highest jump at %.3f um (same measure, no fit):' % cut)
vari = {int(r['source_id']): r for r in csv.DictReader(open(os.path.join(os.path.dirname(out), 'data_catalogs', 'vari_%s.csv' % name)))}
stars = {int(r['source_id']): r for r in csv.DictReader(open(os.path.join(os.path.dirname(out), 'data_catalogs', 'stars_%s.csv' % name)))}
order = np.argsort(-np.nan_to_num(J, nan=-99))[:8]
idx = {int(s): k for k, s in enumerate(z['star'].tolist())}
for o in order:
    s = judged[o]; q = stars.get(int(s2[s]), {}); k = idx[s]
    j49 = int(np.argmin(abs(grid - 1.49)))
    print('   Gaia DR3 %d: jump %+.1f%%; colour %.2f, %.1f mJy, parallax %s mas, G %s; fitted cliff at 1.49 um %+.1f +- %.1f%%; Gaia variable table: %s'
          % (s2[s], J[o], c2[s], m2[s], q.get('parallax', '?')[:6], q.get('phot_g_mean_mag', '?')[:6], 100 * z['depth'][k][j49], 100 * z['err'][k][j49], 'listed' if int(s2[s]) in vari else 'not listed'))
