#!/usr/bin/env python3
"""giants_check.py: is the jump near 1.50 um of Gaia DR3 2080277241006333568 a property of luminous red giants? (test 09 of idea 3)

    cd cutoff && ../flarestack/.venv/bin/python -B extra/advocate/giants_check.py [patch, default kepler] [source id] [cutoff]

The reading "a band of giants, judged in a colour group that is mostly dwarfs" can fail: if it holds, the jump (no fit: four bins
of 0.055 um around the cutoff, the middle difference minus the mean of its neighbours) grows with luminosity among stars of the
star's colour, and the star lies inside the range of stars as luminous as it is. Luminosity from Gaia: absolute magnitude
M_G = G + 5 log10(parallax in mas / 100), not corrected for dust. Also printed: the dip itself, image by image, against the middle
spectrum of the giants and of the dwarfs of that colour.

Reads single stars from rows.npy by memory map. Writes nothing.
"""
import csv, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import patch as P
import search2, visits as V

name = sys.argv[1] if len(sys.argv) > 1 else 'kepler'
sid = int(sys.argv[2]) if len(sys.argv) > 2 else 2080277241006333568
cut = float(sys.argv[3]) if len(sys.argv) > 3 else 1.495
search2.init(name)
ROWS, IMG = search2._G['rows'], search2._G['img']
out = P.out_dir(name)
z = np.load(os.path.join(out, 'search3.npz')); g = np.load(os.path.join(out, 'search6_groups.npz'))
col = z['bp'] - z['rp']
cat = {int(r['source_id']): r for r in csv.DictReader(open(os.path.join(os.path.dirname(out), 'data_catalogs', 'stars_%s.csv' % name)))}
E = (cut - 0.11, cut - 0.055, cut, cut + 0.055, cut + 0.11)
BIN = 0.03; EDGES = np.arange(1.15, 1.63 + 1e-9, BIN)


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
    r = np.array(ROWS[a:b]); det, mjd = IMG['det'][r['img']], IMG['mjd'][r['img']]
    k, _ = search2.clean(r, det)
    return r['wave'][k].astype(float), r['f5'][k].astype(float), det[k], mjd[k]


def jump(w, f, d):
    m = []
    for a, b in zip(E[:-1], E[1:]):
        k = (w >= a) & (w < b) & (d == 2)
        if k.sum() < 2:
            return np.nan
        m.append(np.log(np.median(f[k])))
    return 100 * ((m[2] - m[1]) - 0.5 * ((m[1] - m[0]) + (m[3] - m[2])))


def binned(w, f, d):
    o = np.full(len(EDGES) - 1, np.nan); k2 = d == 2; m = np.median(f[k2 & (w >= 1.15)])
    for b in range(len(EDGES) - 1):
        k = k2 & (w >= EDGES[b]) & (w < EDGES[b + 1])
        if k.sum() >= 2:
            o[b] = np.median(f[k]) / m
    return o


def absmag(s_id):
    q = cat.get(int(s_id))
    try:
        plx, G = float(q['parallax']), float(q['phot_g_mean_mag'])
    except (TypeError, ValueError, KeyError):
        return np.nan, np.nan
    return (G + 5 * np.log10(plx / 100.0) if plx > 0.05 else np.nan), plx


i = int(np.where(z['source_id'] == sid)[0][0]); star = int(z['star'][i])
w0, f0, d0, t0 = get(star); J0 = jump(w0, f0, d0); M0, plx0 = absmag(sid)
print('the star: colour %.2f, parallax %.3f mas, M_G %+.2f (no dust correction), jump at %.3f um %+.1f%%' % (col[i], plx0, M0, cut, J0))
src = dict(zip(z['star'].tolist(), z['source_id'].tolist())); c2 = dict(zip(z['star'].tolist(), col.tolist())); m2 = dict(zip(z['star'].tolist(), z['mjy'].tolist()))
cand = [s for s in g['judged_star'].tolist() if s != star and abs(c2[s] - col[i]) <= 0.10 and 20 <= m2[s] <= 90]
np.random.default_rng(5).shuffle(cand)
J = []; M = []; PL = []; B = []
for s in cand[:5000]:
    w, f, d, t = get(s)
    J.append(jump(w, f, d)); a, p = absmag(src[s]); M.append(a); PL.append(p); B.append(binned(w, f, d))
J, M, PL, B = np.array(J), np.array(M), np.array(PL), np.array(B)
ok = np.isfinite(J) & np.isfinite(M)
rob = lambda v: 1.4826 * np.median(abs(v - np.median(v)))
print('\n1. THE JUMP AGAINST LUMINOSITY, %d judged stars of the %s field with colour within 0.10 of the star\'s, 20 to 90 mJy' % (ok.sum(), name))
print('   absolute magnitude M_G      stars   jump: middle   spread   highest   at or above the star\'s')
for lo, hi in ((-9, -1), (-1, 0), (0, 1), (1, 2.5), (2.5, 5), (5, 7), (7, 12)):
    k = ok & (M >= lo) & (M < hi)
    if k.sum() >= 5:
        print('   %+5.1f to %+5.1f              %5d      %+5.1f%%      %4.1f%%    %+5.1f%%      %d' % (lo, hi, k.sum(), np.median(J[k]), rob(J[k]), J[k].max(), (J[k] >= J0).sum()))
k = ok & (abs(M - M0) <= 0.75)
print('   stars within 0.75 mag of the star\'s M_G: %d; jump: middle %+.1f%%, spread %.1f%%; the star is %.1f spreads above; at or above it: %d (%.1f%%)'
      % (k.sum(), np.median(J[k]), rob(J[k]), (J0 - np.median(J[k])) / rob(J[k]), (J[k] >= J0).sum(), 100 * (J[k] >= J0).mean()))
gi = ok & (M < 1.0); dw = ok & (M > 5.0)
print('   giants (M_G below +1): %d, middle %+.1f%%, spread %.1f%%, at or above the star\'s %d; dwarfs (M_G above +5): %d, middle %+.1f%%, spread %.1f%%, at or above %d'
      % (gi.sum(), np.median(J[gi]), rob(J[gi]), (J[gi] >= J0).sum(), dw.sum(), np.median(J[dw]), rob(J[dw]), (J[dw] >= J0).sum()))

print('\n2. THE SPECTRUM OF DETECTOR 2 in bins of %.2f um, each star divided by its own median there: the star, the giants, the dwarfs' % BIN)
mine = binned(w0, f0, d0); G_ = np.nanmedian(B[gi], axis=0); D_ = np.nanmedian(B[dw], axis=0)
print('   bin            star    giants   dwarfs   giants over dwarfs   star over giants')
for b in range(len(EDGES) - 1):
    if np.isfinite(mine[b]):
        print('   %.2f to %.2f   %.3f   %.3f    %.3f       %+5.1f%%              %+5.1f%%' % (EDGES[b], EDGES[b + 1], mine[b], G_[b], D_[b], 100 * (G_[b] / D_[b] - 1), 100 * (mine[b] / G_[b] - 1)))

print('\n3. BAND OR CLIFF: the star image by image over the middle spectrum of the giants (interpolated), means in three windows')
cen = 0.5 * (EDGES[:-1] + EDGES[1:]); okb = np.isfinite(G_)
k2 = (d0 == 2) & (w0 >= 1.17) & (w0 <= 1.62)
rr = f0[k2] / np.median(f0[(d0 == 2) & (w0 >= 1.15)]) / np.interp(w0[k2], cen[okb], G_[okb]); ww = w0[k2]; lab = V.visits(t0)[k2]
def win(a, b, sel=None):
    k = (ww >= a) & (ww < b) if sel is None else (ww >= a) & (ww < b) & sel
    return (100 * (np.mean(rr[k]) - 1), 100 * np.std(rr[k], ddof=1) / np.sqrt(k.sum()), int(k.sum())) if k.sum() >= 2 else (np.nan, np.nan, int(k.sum()))
for lab_, sel in (('all visits', None),) + tuple(('visit %d' % v, lab == v) for v in np.unique(lab)):
    A, Bw, Cw = win(1.30, 1.42, sel), win(1.42, cut, sel), win(cut, 1.62, sel)
    print('   %-10s 1.30 to 1.42 um: %+5.1f +- %.1f%% (%d images) | 1.42 to %.3f: %+5.1f +- %.1f%% (%d) | %.3f to 1.62: %+5.1f +- %.1f%% (%d)' % (lab_, A[0], A[1], A[2], cut, Bw[0], Bw[1], Bw[2], cut, Cw[0], Cw[1], Cw[2]))
A, Bw, Cw = win(1.30, 1.42), win(1.42, cut), win(cut, 1.62)
print('   a cliff at %.3f um keeps everything blueward equally dim: the first two windows would be alike. They differ by %.1f +- %.1f%%; the first and the third by %.1f +- %.1f%%'
      % (cut, A[0] - Bw[0], np.hypot(A[1], Bw[1]), Cw[0] - A[0], np.hypot(A[1], Cw[1])))
