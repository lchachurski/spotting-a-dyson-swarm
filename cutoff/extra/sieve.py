#!/usr/bin/env python3
"""sieve.py: read the table of search2.py and say what the high scores are. A first sieve, not a list of candidates.

    python extra/sieve.py kepler

Clean stars: 70 or more images after the stricter rules, 6 to 140 mJy, single-image scatter up to 4%, a Gaia colour,
and no sign of a neighbour in the measuring box (7 x 7 sum not unusually larger than the 5 x 5 sum).
Known natural families of apparent cliffs: hot blue stars near 0.82 to 0.92 micrometres (hydrogen lines) and red
stars beyond 1.35 micrometres (their own bands). Everything else that scores 6 or more is listed.
"""
import csv, os, sys
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rob = lambda v: 1.4826 * np.median(abs(v - np.median(v)))


def main():
    name = sys.argv[1]
    out = os.path.join(HERE, 'out_patch_' + name)
    rows = list(csv.DictReader(open(os.path.join(out, 'search2.csv'))))
    f = lambda k: np.array([float(r[k]) if r[k] not in ('', 'nan', '--') else np.nan for r in rows])
    d = {k: f(k) for k in rows[0] if k != 'source_id'}; sid = np.array([r['source_id'] for r in rows])
    col = d['bp'] - d['rp']; z = d['best_z']
    k = (d['images'] >= 70) & (d['median_mjy'] >= 6) & (d['median_mjy'] <= 140) & np.isfinite(col) & (d['scatter_pct'] <= 4) & np.isfinite(z)
    crowd = np.median(d['f7_over_f5'][k]) + 3 * rob(d['f7_over_f5'][k]); n_before = k.sum(); k &= d['f7_over_f5'] <= crowd
    print('%d stars searched; %d bright and steady enough; %d clean after dropping crowded ones (7x7 over 5x5 above %.3f)' % (len(sid), n_before, k.sum(), crowd))
    print('ordinary stars: single-image scatter %.1f%% at the median; join between the detectors %+.1f%% at the median, spread %.1f%%; uncertainty of a cliff in one star %.1f%%' % (
        np.median(d['scatter_pct'][k]), np.median(d['join_pct'][k]), rob(d['join_pct'][k]), np.median(d['best_err_pct'][k])))
    print('score of the strongest cliff: median %.1f, 99%% of stars below %.1f, highest %.1f' % (np.median(z[k]), np.percentile(z[k], 99), z[k].max()))
    print('   at or above 5: %d   6: %d   7: %d   8: %d   10: %d' % tuple(int((k & (z >= t)).sum()) for t in (5, 6, 7, 8, 10)))
    hi = k & (z >= 6)
    print('where the %d cliffs scoring 6 or more sit (colour BP-RP: about 0 is hot and blue, 1 Sun-like, 2 and more cool and red):' % hi.sum())
    for lo, up in ((0.82, 0.92), (0.92, 1.07), (1.15, 1.35), (1.35, 1.57)):
        m = hi & (d['best_cut_um'] >= lo) & (d['best_cut_um'] < up)
        if m.sum():
            print('   %.2f to %.2f um: %3d stars; colour median %.2f (middle half %.2f to %.2f); depth median %.0f%%, largest %.0f%%' % (
                lo, up, m.sum(), np.median(col[m]), np.percentile(col[m], 25), np.percentile(col[m], 75), np.median(d['best_cliff_pct'][m]), d['best_cliff_pct'][m].max()))
    fam = ((d['best_cut_um'] < 0.92) & (col < 0.6)) | ((d['best_cut_um'] >= 1.35) & (col > 1.2))
    odd = hi & ~fam
    print('\nscoring 6 or more and not in the two known families: %d stars. The 20 highest:' % odd.sum())
    print('   %-20s %6s %6s %6s %5s %7s %4s %5s %6s | %6s %7s %5s %6s | %s' % ('Gaia DR3', 'RP', 'BP-RP', 'teff', 'logg', 'mJy', 'img', 'scat%', '7x7/5x5', 'cut um', 'cliff%', '+-', 'score', 'fixed cutoffs 0.87 0.95 1.00 1.25 1.40, %'))
    order = [i for i in np.argsort(-z) if odd[i]]
    for i in order[:20]:
        print('   %-20s %6.2f %6.2f %6.0f %5.1f %7.1f %4d %5.1f %6.3f | %6.2f %+7.1f %5.1f %6.1f | %s' % (sid[i], d['rp'][i], col[i], d['teff'][i], d['logg'][i], d['median_mjy'][i], d['images'][i],
              d['scatter_pct'][i], d['f7_over_f5'][i], d['best_cut_um'][i], d['best_cliff_pct'][i], d['best_err_pct'][i], z[i], ' '.join('%+.0f' % d[c][i] for c in ('cliff_087', 'cliff_095', 'cliff_100', 'cliff_125', 'cliff_140'))))
    with open(os.path.join(out, 'sieve_not_in_families.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['source_id', 'ra', 'dec', 'rp', 'bp_rp', 'teff', 'logg', 'median_mjy', 'images', 'scatter_pct', 'best_cut_um', 'best_cliff_pct', 'best_err_pct', 'best_z'])
        for i in order:
            w.writerow([sid[i], d['ra'][i], d['dec'][i], d['rp'][i], round(col[i], 3), d['teff'][i], d['logg'][i], d['median_mjy'][i], int(d['images'][i]), d['scatter_pct'][i], d['best_cut_um'][i],
                        d['best_cliff_pct'][i], d['best_err_pct'][i], z[i]])
    top = np.argsort(-np.where(k, z, -1))[:20]
    print('\nthe 20 highest scores of all clean stars, whatever the family:')
    for i in top:
        print('   %-20s RP %5.2f colour %5.2f teff %6.0f %6.1f mJy | %.2f um %+6.1f%% score %5.1f%s' % (sid[i], d['rp'][i], col[i], d['teff'][i], d['median_mjy'][i], d['best_cut_um'][i], d['best_cliff_pct'][i], z[i],
              '' if fam[i] else '   (not in a known family)'))
    d1, cc, ce = d['d1_change_pct'], d['colour_change_pct'], d['colour_change_err']; d2 = d1 - cc
    v = k & np.isfinite(d1) & np.isfinite(ce) & (ce > 0); sig = np.where(v, abs(cc) / np.where(ce > 0, ce, 1), 0)
    dim = v & (sig >= 5) & (abs(d1) >= 4) & (abs(d2) <= 0.25 * abs(d1))
    print('\nchanges between visits: %d stars with two visits or more; colour of the change beyond 5 times its uncertainty in %d; changed by 4%% or more in detector 1 alone: %d' % (v.sum(), int((sig >= 5).sum()), dim.sum()))
    for i in np.where(dim)[0][:8]:
        print('   %-20s RP %5.2f colour %.2f %6.1f mJy: detector 1 %+.1f%%, detector 2 %+.1f%% (uncertainty %.1f%%)' % (sid[i], d['rp'][i], col[i], d['median_mjy'][i], d1[i], d2[i], ce[i]))


if __name__ == '__main__':
    main()
