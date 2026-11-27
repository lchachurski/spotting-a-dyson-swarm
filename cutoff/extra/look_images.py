#!/usr/bin/env python3
"""look_images.py: the single images of one star between two wavelengths, as the search saw them.

    python extra/look_images.py mid 1204320619485392384 1.10 1.30

For every image of the star between the two wavelengths (micrometres), in order of time: when it was taken (MJD),
its wavelength, its detector, the star's brightness against a smooth curve through all the star's kept images (a
curve with no cliff in it), the share of the 5 x 5 light that falls in the inner 3 x 3 pixels, the light in the
7 x 7 box over the 5 x 5 box, the sky level, where on the detector the star fell, and whether the search kept the
image. The column "other stars" is the check that a low image is the star's doing and not the image's: the median
brightness of the other stars on the same image (5 mJy and more, clean 5 x 5 box), each against its own images at
the same wavelength (within 0.02 micrometres) taken on other days, with their number in brackets. The last lines
say how the star's other images scatter around the same curve, and how the images of the window are spread over
the visits.

Written on 18 November 2026 for the second look at stars whose score came from a few low images.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P, step
import search2


def others(C, image, me):
    """The other stars on one image: median of (brightness on this image / the same star's brightness at the same wavelength on other days) - 1, in %.
    C holds the needed columns of the table in memory."""
    here = np.where((C['img'] == image) & (C['bad'] == 0) & (C['f5'] >= 5e3) & (C['star'] != me))[0]
    t0, d0, ratios = C['mjd'][image], C['det'][image], []
    first, last = np.searchsorted(C['star'], C['star'][here]), np.searchsorted(C['star'], C['star'][here], side='right')
    for p, a, b in zip(here, first, last):
        qi = C['img'][a:b]
        same = (abs(C['wave'][a:b] - C['wave'][p]) < 0.02) & (C['bad'][a:b] == 0) & (C['f5'][a:b] > 0) & (abs(C['mjd'][qi] - t0) > 0.5) & (C['det'][qi] == d0)
        if same.sum() >= 2:
            ratios.append(C['f5'][p] / np.median(C['f5'][a:b][same]))
    if len(ratios) < 5:
        return 'too few (%d)' % len(ratios)
    ratios = np.array(ratios)
    return '%+5.1f%% (%d stars, spread %.1f%%)' % (100 * (np.median(ratios) - 1), len(ratios), 100 * 1.4826 * np.median(abs(ratios - np.median(ratios))))


def main():
    name, sid, lo, hi = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
    out = P.out_dir(name)
    cat = P.load_catalogue(name)
    search2.init(name)
    rows, img = search2._G['rows'], search2._G['img']
    i = np.where(cat['source_id'] == sid)[0]
    if not len(i):
        print(sid, 'not in the list'); return
    a, b = np.searchsorted(rows['star'], i[0]), np.searchsorted(rows['star'], i[0], side='right')
    r = rows[a:b]
    det, mjd = img['det'][r['img']], img['mjd'][r['img']]
    k, n0 = search2.clean(r, det)
    w, f = r['wave'].astype(float), r['f5'].astype(float)
    o = step.fit(w[k], f[k], det[k].astype(float))
    x = (np.log(w) - np.log(1.1)) / 0.4
    model = o['med'] * (sum(o['coef'][j] * x ** j for j in range(step.ORDER + 1)) + o['coef'][step.ORDER + 1] * (det == 2))
    rel = 100 * (f / model - 1)
    print('Gaia DR3 %d in patch %s: %d images, %d kept by the rules of the search, median %.1f mJy, scatter of the kept images around the smooth curve %.1f%%' % (
        sid, name, len(r), k.sum(), np.median(f[k]) / 1e3, 100 * o['rms']))
    print('    MJD          um     det  against curve   3x3/5x5  7x7/5x5      sky      x     y   kept   other stars')
    m = (w >= lo) & (w < hi) & np.isfinite(f)
    C = {'star': np.array(rows['star']), 'img': np.array(rows['img']), 'wave': np.array(rows['wave']), 'f5': np.array(rows['f5']), 'bad': np.array(rows['bad_ap']),
         'mjd': img['mjd'], 'det': img['det']}
    for j in np.argsort(mjd):
        if m[j]:
            print('   %10.4f  %6.3f   %d    %+7.1f%%       %5.2f    %5.2f   %7.1f   %4d  %4d   %-4s   %s' % (mjd[j], w[j], det[j], rel[j], r['f3'][j] / f[j] if f[j] > 0 else np.nan,
                                                                                                         r['f7'][j] / f[j] if f[j] > 0 else np.nan, r['bkg'][j], r['x'][j], r['y'][j], 'yes' if k[j] else 'no',
                                                                                                         others(C, int(r['img'][j]), int(i[0]))), flush=True)
    inw, outw = m & k, k & ~m
    print('kept images in the window: %d, median %+.1f%% against the curve; kept images outside it: %d, median %+.1f%%, spread %.1f%%' % (
        inw.sum(), np.median(rel[inw]) if inw.sum() else np.nan, outw.sum(), np.median(rel[outw]), 1.4826 * np.median(abs(rel[outw] - np.median(rel[outw])))))
    lab = np.zeros(len(mjd), int); order = np.argsort(mjd)
    for p, q in zip(order[:-1], order[1:]):
        lab[q] = lab[p] + (mjd[q] - mjd[p] > 60)
    for v in np.unique(lab):
        mv = inw & (lab == v)
        if mv.sum():
            print('   visit around MJD %.0f: %d kept images of the window, taken within %.1f days, median %+.1f%%' % (np.mean(mjd[lab == v]), mv.sum(), np.ptp(mjd[mv]), np.median(rel[mv])))


if __name__ == '__main__':
    main()
