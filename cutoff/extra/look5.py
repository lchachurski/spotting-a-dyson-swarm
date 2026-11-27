#!/usr/bin/env python3
"""look5.py: second look at a star that search5.py put above a bar. Written 20 November 2026.

    python extra/look5.py north 3929660643641204096 1.33

Prints, around the trial cutoff: the star's brightness against its own smooth curve in steps of 0.02 micrometres,
for all images and for each visit; the cliff fitted in each visit alone (a cliff that belongs to the star holds
in every visit); the cliff at the neighbouring cutoffs; where on the detector and when the images on either side
were taken; and what Gaia lists for the star.
"""
import csv, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search2, search3
from search3 import rob


def main():
    name, sid, cut = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
    search2.init(name); G = search2._G; step, vis = G['step'], G['visits']
    cat = P.load_catalogue(name); s = int(np.where(cat['source_id'] == sid)[0][0])
    col = np.array(G['rows']['star'][:]) if False else None
    rows = G['rows']; a, b = np.searchsorted(rows['star'], s), np.searchsorted(rows['star'], s, side='right')
    r = rows[a:b]; det, mjd = G['img']['det'][r['img']], G['img']['mjd'][r['img']]
    k, n0 = search2.clean(r, det)
    w, f, d, t = r['wave'][k].astype(float), r['f5'][k].astype(float), det[k].astype(float), mjd[k].astype(float)
    x, y = r['x'][k].astype(float), r['y'][k].astype(float)
    o = step.fit(w, f, d); keep = o['keep']
    res = f / o['base'] / (1 + o['join'] * (d == 2)) - 1
    lab = vis.visits(t)
    print('%s  Gaia DR3 %d: RP %.2f, BP-RP %.2f, Gaia teff %s, logg %s, parallax %.2f mas, RUWE %.2f; %d images kept of %d, median %.1f mJy, scatter %.1f%%, join %+.1f%%' % (
        name, sid, cat['phot_rp_mean_mag'][s], cat['phot_bp_mean_mag'][s] - cat['phot_rp_mean_mag'][s], cat['teff_gspphot'][s], cat['logg_gspphot'][s], cat['parallax'][s], cat['ruwe'][s],
        int(k.sum()), n0, np.median(f) / 1e3, 100 * o['rms'], 100 * o['join']))
    for kind in ('vari', 'hot'):
        p = os.path.join(P.CAT, '%s_%s.csv' % (kind, name)); hit = None
        for row in csv.DictReader(open(p)):
            if int(row['source_id']) == sid:
                hit = row; break
        print('   Gaia %s table: %s' % ('variability' if kind == 'vari' else 'hot-star', ', '.join('%s %s' % kv for kv in list(hit.items())[1:]) if hit else 'not in it'))
    vs = [v for v in np.unique(lab)]
    print('visits: ' + '; '.join('%d: MJD %.0f to %.0f, %d images (det 1 %d, det 2 %d)' % (v, t[lab == v].min(), t[lab == v].max(), (lab == v).sum(), ((lab == v) & (d == 1)).sum(), ((lab == v) & (d == 2)).sum()) for v in vs))
    edges = np.round(np.arange(cut - 0.20, cut + 0.2001, 0.02), 3)
    print('brightness against the smooth curve (no cliff term), percent, in steps of 0.02 um; n images in brackets; the trial cutoff is at %.2f' % cut)
    print('   from um   ' + ' '.join('%7.2f' % e for e in edges[:-1]))
    for lab_, sel in [('all', keep)] + [('visit %d' % v, keep & (lab == v)) for v in vs]:
        cells = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            m = sel & (w >= lo) & (w < hi)
            cells.append('%+5.1f(%d)' % (100 * np.median(res[m]), m.sum()) if m.sum() else '    .  ')
        print('   %-8s ' % lab_ + ' '.join('%7s' % c for c in cells))
    print('the cliff at this cutoff and its neighbours, all images: ' + '; '.join('%.2f: %+.1f +- %.1f' % (c, 100 * q['cliff'], 100 * q['cliff_err']) for c in np.round(np.arange(cut - 0.04, cut + 0.041, 0.02), 2)
          for q in [step.fit(w, f, d, c)]))
    for v in vs:
        m = lab == v
        nb, nr = (m & (w >= cut - search3.LOCAL) & (w < cut)).sum(), (m & (w >= cut) & (w < cut + search3.LOCAL)).sum()
        if nb >= 4 and nr >= 4 and m.sum() >= 30:
            try:
                q = step.fit(w[m], f[m], d[m], cut)
                print('   visit %d alone: cliff %+.1f +- %.1f%% (%d images just bluer, %d just redder)' % (v, 100 * q['cliff'], 100 * q['cliff_err'], nb, nr))
            except Exception as e:
                print('   visit %d alone: no fit (%s)' % (v, type(e).__name__))
        else:
            print('   visit %d alone: too few images near the cutoff (%d bluer, %d redder)' % (v, nb, nr))
    # leave one visit out
    for v in vs:
        m = lab != v
        try:
            q = step.fit(w[m], f[m], d[m], cut)
            print('   without visit %d: cliff %+.1f +- %.1f%%' % (v, 100 * q['cliff'], 100 * q['cliff_err']))
        except Exception:
            pass
    for side, m in (('just bluer (%.2f to %.2f)' % (cut - 0.08, cut), keep & (w >= cut - 0.08) & (w < cut)), ('just redder (%.2f to %.2f)' % (cut, cut + 0.08), keep & (w >= cut) & (w < cut + 0.08))):
        print('   images %s: %d; days %s; detector x %s, y %s; brightness %s' % (side, m.sum(), ' '.join('%.1f' % v for v in np.sort(t[m])), ' '.join('%d' % v for v in x[m][np.argsort(t[m])]),
              ' '.join('%d' % v for v in y[m][np.argsort(t[m])]), ' '.join('%+.0f' % (100 * v) for v in res[m][np.argsort(t[m])])))


if __name__ == '__main__':
    main()
