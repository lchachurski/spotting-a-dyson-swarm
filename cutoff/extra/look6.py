#!/usr/bin/env python3
"""look6.py: closer look at a star that changed between visits at the short wavelengths alone. Written 20 November 2026.

    python extra/look6.py kepler 2129939398090453504

Visit by visit and detector by detector (1 and 2 from the patch table; 4 and 5 from out_changers/, which
`spectra.py batch --det 4,5` wrote): the star's level against its own smooth curve, when it was photographed,
and for detector 1 the things that would give away a fault of the measurement: the sky level around the star,
its scatter, how the light is shared between the inner and outer boxes, and where on the detector the star lay.
"""
import csv, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search2
from search3 import rob


def main():
    name, sid = sys.argv[1], int(sys.argv[2])
    search2.init(name); G = search2._G; step, vis = G['step'], G['visits']
    cat = P.load_catalogue(name); s = int(np.where(cat['source_id'] == sid)[0][0])
    rows = G['rows']; a, b = np.searchsorted(rows['star'], s), np.searchsorted(rows['star'], s, side='right')
    r = rows[a:b]; det, mjd = G['img']['det'][r['img']], G['img']['mjd'][r['img']]
    k, n0 = search2.clean(r, det)
    w, f, d, t = r['wave'][k].astype(float), r['f5'][k].astype(float), det[k].astype(float), mjd[k].astype(float)
    o = step.fit(w, f, d); keep = o['keep']
    res = 100 * (f / o['base'] / (1 + o['join'] * (d == 2)) - 1)
    lab = vis.visits(t)
    print('%s Gaia DR3 %d: RP %.2f, BP-RP %.2f, teff %s, parallax %.2f mas, RUWE %.2f; %.1f mJy, %d images kept, scatter %.1f%%, join %+.1f%%' % (
        name, sid, cat['phot_rp_mean_mag'][s], cat['phot_bp_mean_mag'][s] - cat['phot_rp_mean_mag'][s], cat['teff_gspphot'][s], cat['parallax'][s], cat['ruwe'][s], np.median(f) / 1e3, int(k.sum()), 100 * o['rms'], 100 * o['join']))
    rr = r[k]
    print('detectors 1 and 2, visit by visit (level against the smooth curve, percent):')
    for v in np.unique(lab):
        for dd in (1, 2):
            m = (lab == v) & (d == dd) & keep
            if m.sum() < 3:
                continue
            f3, f7 = rr['f3'][m].astype(float), rr['f7'][m].astype(float)
            print('   visit %d det %d: MJD %.1f to %.1f, %2d images, level %+5.1f +- %.1f | sky %.3f (scatter %.3f) MJy/sr, inner box share %.3f, outer over middle %.3f, x %4.0f to %4.0f, y %4.0f to %4.0f' % (
                v, dd, t[m].min(), t[m].max(), m.sum(), np.median(res[m]), 1.2533 * np.std(res[m]) / np.sqrt(m.sum()), np.median(rr['bkg'][m]), np.median(rr['rms'][m]),
                np.median(f3 / f[m]), np.median(f7 / f[m]), rr['x'][m].min(), rr['x'][m].max(), rr['y'][m].min(), rr['y'][m].max()))
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'out_changers', '%s_%d.csv' % (name, sid))
    if os.path.exists(path):
        c = list(csv.DictReader(open(path)))
        print('detectors 4 and 5, visit by visit (level against a smooth curve through all visits, percent):')
        for dd in (4, 5):
            q = [x for x in c if int(x['det']) == dd and int(x['bad_ap']) == 0 and int(x['bad_core']) == 0 and float(x['f5_ujy']) > 0]
            if len(q) < 12:
                continue
            tt = np.array([float(x['mjd']) for x in q]); ww = np.array([float(x['wave_um']) for x in q]); ff = np.array([float(x['f5_ujy']) for x in q])
            sk = np.array([float(x['bkg_mjysr']) for x in q])
            cf = np.polyfit(np.log(ww), np.log(ff), 3); rs = 100 * (ff / np.exp(np.polyval(cf, np.log(ww))) - 1)
            good = abs(rs - np.median(rs)) <= 4 * max(rob(rs), 0.5)
            cf = np.polyfit(np.log(ww[good]), np.log(ff[good]), 3); rs = 100 * (ff / np.exp(np.polyval(cf, np.log(ww))) - 1)
            lv = vis.visits(tt)
            for v in np.unique(lv):
                m = (lv == v) & good
                if m.sum() >= 3:
                    print('   visit %d det %d: MJD %.1f to %.1f, %2d images, level %+5.1f +- %.1f | sky %.3f MJy/sr, median %.1f mJy' % (v, dd, tt[m].min(), tt[m].max(), m.sum(), np.median(rs[m]), 1.2533 * np.std(rs[m]) / np.sqrt(m.sum()), np.median(sk[m]), np.median(ff[m]) / 1e3))
    # detector 1 exposure by exposure in the visits, in order of time
    print('detector 1, image by image (day, wavelength, level %):')
    for v in np.unique(lab):
        m = np.where((lab == v) & (d == 1) & keep)[0]; m = m[np.argsort(t[m])]
        print('   visit %d: ' % v + ' '.join('%.1f:%.2f:%+.0f' % (t[i], w[i], res[i]) for i in m))


if __name__ == '__main__':
    main()
