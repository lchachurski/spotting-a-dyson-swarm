#!/usr/bin/env python3
"""outliers.py: which stars of a patch stand out from stars of their own kind? A first sieve, not a list of candidates.

    python extra/outliers.py kepler_interim

Reads out_patch_<name>/search.csv (one row per star from patch.py search). Ordinary stars show apparent cliffs that
come from their own spectra, and those depend on the star's temperature. So every star is compared with stars of
the same Gaia colour and similar brightness: how far is its cliff depth, at each of five trial cutoffs, from the
middle of its group, in units of the group's own spread?

Kept for the comparison: stars whose every image has been read (if the patch is still running), with 80 or more
usable images, 6 to 140 mJy, single-image scatter up to 4%, and no sign of a neighbour in the measuring box (the
7 x 7 sum is not unusually larger than the 5 x 5 sum).

A positive cliff means the blue side is dimmer, the sign a swarm would give.
Also listed: stars that changed between two visits in detector 1 (bluer than 1.1 micrometres) but not in detector 2.
"""
import csv, os, sys
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUTS = [('cliff_087', 0.87), ('cliff_095', 0.95), ('cliff_100', 1.00), ('cliff_125', 1.25), ('cliff_140', 1.40)]
rob = lambda v: 1.4826 * np.median(abs(v - np.median(v)))


def main():
    name = sys.argv[1]
    out = os.path.join(HERE, 'out_patch_' + name)
    rows = list(csv.DictReader(open(os.path.join(out, 'search.csv'))))
    f = lambda k: np.array([float(r[k]) if r[k] not in ('', 'nan', '--') else np.nan for r in rows])
    d = {k: f(k) for k in rows[0] if k != 'source_id'}
    sid = np.array([r['source_id'] for r in rows])
    lim = None
    p = os.path.join(out, 'complete_below_dec.txt')
    if os.path.exists(p):
        t = open(p).read().strip(); lim = None if t == 'None' else float(t)
    col = d['bp'] - d['rp']
    n0 = len(sid)
    k = np.ones(n0, bool)
    if lim is not None:
        k &= d['dec'] <= lim
    n1 = k.sum()
    k &= (d['images'] >= 80) & (d['median_mjy'] >= 6) & (d['median_mjy'] <= 140) & np.isfinite(col) & (d['scatter_pct'] <= 4)
    n2 = k.sum()
    r75 = d['f7_over_f5'][k]
    crowd = np.median(r75) + 3 * rob(r75)
    k &= d['f7_over_f5'] <= crowd
    n3 = k.sum()
    print('%d stars searched; %d with every image read%s; %d of those bright and steady enough; %d left after dropping crowded ones (7x7 over 5x5 above %.3f)' % (
        n0, n1, '' if lim is None else ' (south of declination %.1f)' % lim, n2, n3, crowd))
    idx = np.where(k)[0]
    # groups: ten equal slices of colour, three of brightness
    ce = np.quantile(col[idx], np.linspace(0, 1, 11)); ce[-1] += 1e-6
    be = np.array([6, 15, 40, 140.001])
    cg = np.clip(np.digitize(col[idx], ce) - 1, 0, 9); bg = np.clip(np.digitize(d['median_mjy'][idx], be) - 1, 0, 2)
    Z = np.full((len(idx), len(CUTS)), np.nan); spread = {}
    for ci in range(10):
        for bi in range(3):
            g = (cg == ci) & (bg == bi)
            if g.sum() < 30:
                continue
            for j, (key, _) in enumerate(CUTS):
                v = d[key][idx][g]
                s = rob(v)
                Z[g, j] = (v - np.median(v)) / max(s, 1e-6)
                spread.setdefault(j, []).append(s)
    z = d['best_z'][idx]
    print('raw score of the strongest cliff (no comparison yet): median %.1f, 99%% below %.1f, highest %.1f' % (np.median(z), np.percentile(z, 99), z.max()))
    print('\nagainst stars of the same colour and brightness: spread of the cliff depth within a group, and stars standing out on the swarm side')
    for j, (key, cut) in enumerate(CUTS):
        zz = Z[:, j]; dep = d[key][idx]
        print('   cutoff %.2f um: typical spread %.1f%%; %4d stars beyond 5 spreads, %3d of them with a cliff deeper than 8%%, %3d deeper than 15%%' % (
            cut, np.median(spread[j]), int((zz >= 5).sum()), int(((zz >= 5) & (dep >= 8)).sum()), int(((zz >= 5) & (dep >= 15)).sum())))
    zmax = np.nanmax(np.where(np.isfinite(Z), Z, -np.inf), axis=1); jmax = np.nanargmax(np.where(np.isfinite(Z), Z, -np.inf), axis=1)
    order = np.argsort(-zmax)
    fields = ['source_id', 'ra', 'dec', 'rp', 'bp_rp', 'teff', 'logg', 'median_mjy', 'images', 'scatter_pct', 'f7_over_f5', 'cutoff_um', 'cliff_pct', 'spreads', 'best_cut_um', 'best_cliff_pct',
              'best_z', 'join_pct', 'd1_change_pct', 'colour_change_pct']
    with open(os.path.join(out, 'outliers.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(fields)
        for o in order[:300]:
            i = idx[o]
            w.writerow([sid[i], d['ra'][i], d['dec'][i], d['rp'][i], round(col[i], 3), d['teff'][i], d['logg'][i], d['median_mjy'][i], int(d['images'][i]), d['scatter_pct'][i], d['f7_over_f5'][i],
                        CUTS[jmax[o]][1], d[CUTS[jmax[o]][0]][i], round(zmax[o], 1), d['best_cut_um'][i], d['best_cliff_pct'][i], d['best_z'][i], d['join_pct'][i], d['d1_change_pct'][i],
                        d['colour_change_pct'][i]])
    print('\nthe 15 stars furthest from their own kind (swarm side). teff and logg from Gaia; "spreads" = how many group spreads away')
    print('   %-20s %6s %6s %6s %5s %7s %4s %5s %6s | %6s %7s %7s | %s' % ('Gaia DR3', 'RP', 'BP-RP', 'teff', 'logg', 'mJy', 'img', 'scat%', '7x7/5x5', 'cutoff', 'cliff%', 'spreads', 'all five cutoffs, %'))
    for o in order[:15]:
        i = idx[o]
        print('   %-20s %6.2f %6.2f %6.0f %5.1f %7.1f %4d %5.1f %6.3f | %6.2f %+7.1f %7.1f | %s' % (sid[i], d['rp'][i], col[i], d['teff'][i], d['logg'][i], d['median_mjy'][i], d['images'][i],
              d['scatter_pct'][i], d['f7_over_f5'][i], CUTS[jmax[o]][1], d[CUTS[jmax[o]][0]][i], zmax[o], ' '.join('%+.1f' % d[key][i] for key, _ in CUTS)))
    # changes between visits: detector 1 moved, detector 2 did not
    d1, cc, ce_ = d['d1_change_pct'][idx], d['colour_change_pct'][idx], d['colour_change_err'][idx]
    d2 = d1 - cc
    v = np.isfinite(d1) & np.isfinite(ce_) & (ce_ > 0)
    sig = np.where(v, abs(cc) / np.where(v, ce_, 1), 0)
    dim = v & (sig >= 5) & (abs(d1) >= 4) & (abs(d2) <= 0.25 * abs(d1))
    print('\nchanges between two visits: %d stars with two or more visits; colour of the change is beyond 5 times its uncertainty in %d;' % (v.sum(), int((sig >= 5).sum())))
    print('of those, %d changed by 4%% or more bluer than 1.1 um while staying within a quarter of that redder of it:' % dim.sum())
    for o in np.argsort(-sig * dim)[:min(8, int(dim.sum()))]:
        i = idx[o]
        print('   %-20s RP %5.2f BP-RP %5.2f teff %6.0f  %6.1f mJy: detector 1 %+.1f%%, detector 2 %+.1f%% (uncertainty %.1f%%), single-image scatter %.1f%%' % (
            sid[i], d['rp'][i], col[i], d['teff'][i], d['median_mjy'][i], d1[o], d2[o], ce_[o], d['scatter_pct'][i]))


if __name__ == '__main__':
    main()
