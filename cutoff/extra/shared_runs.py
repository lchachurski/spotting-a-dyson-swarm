#!/usr/bin/env python3
"""shared_runs.py: when several stars show a run of low exposures at the same time, is it the exposures or the stars?

    python extra/shared_runs.py cap5 [how many groups to look at, default 4]

Needs `search4.py events` and `judge` (the list search4_brief.csv). Stars set aside for a run of low exposures are
grouped by the time of the run (within half an hour). For the largest groups, every exposure of the run is looked
at: all other stars on that image (5 mJy and more, clean 5 x 5 box) are compared with their own brightness at
the same wavelength (within 0.02 micrometres) on other days, as in look_images.py. They are split in two: stars
at the same wavelength as the low star on that image (within 0.015 micrometres, so in the same band of the
detector), and stars elsewhere on the image. If the band is low and the rest is normal, the exposure is at fault
there and the star is not.

Written on 18 November 2026 for test 04.
"""
import csv, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search2


def ratios(C, image, skip):
    """For the stars on one image: wavelength, and brightness against the same star at that wavelength on other days."""
    here = np.where((C['img'] == image) & (C['bad'] == 0) & (C['f5'] >= 5e3) & ~np.isin(C['star'], skip))[0]
    t0, d0 = C['mjd'][image], C['det'][image]
    first, last = np.searchsorted(C['star'], C['star'][here]), np.searchsorted(C['star'], C['star'][here], side='right')
    wv, ra = [], []
    for p, a, b in zip(here, first, last):
        qi = C['img'][a:b]
        same = (abs(C['wave'][a:b] - C['wave'][p]) < 0.02) & (C['bad'][a:b] == 0) & (C['f5'][a:b] > 0) & (abs(C['mjd'][qi] - t0) > 0.5) & (C['det'][qi] == d0)
        if same.sum() >= 2:
            wv.append(C['wave'][p]); ra.append(C['f5'][p] / np.median(C['f5'][a:b][same]))
    return np.array(wv), np.array(ra)


def main():
    name = sys.argv[1]; top = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    out = P.out_dir(name); cat = P.load_catalogue(name)
    search2.init(name)
    rows, img = search2._G['rows'], search2._G['img']
    L = [r for r in csv.DictReader(open(os.path.join(out, 'search4_brief.csv'))) if r['low_images']]
    t = np.array([float(r['low_mjd']) for r in L]); o = np.argsort(t); L = [L[i] for i in o]; t = t[o]
    lab = np.zeros(len(t), int)
    for i in range(1, len(t)):
        lab[i] = lab[i - 1] + (t[i] - t[i - 1] > 0.02)
    sizes = np.bincount(lab)
    print('%s: %d stars set aside for a run of low exposures; %d of them share the time of their run with another star, in %d groups (sizes: %s)' % (
        name, len(L), int(sizes[sizes > 1].sum()), int((sizes > 1).sum()), ', '.join(str(s) for s in sorted(sizes[sizes > 1], reverse=True))))
    C = {'star': np.array(rows['star']), 'img': np.array(rows['img']), 'wave': np.array(rows['wave']), 'f5': np.array(rows['f5']), 'bad': np.array(rows['bad_ap']), 'mjd': img['mjd'], 'det': img['det']}
    index = {int(s): i for i, s in enumerate(cat['source_id'])}
    for g in np.argsort(-sizes)[:top]:
        if sizes[g] < 2:
            break
        mem = [L[i] for i in np.where(lab == g)[0]]
        ra, dec = np.array([float(m['ra']) for m in mem]), np.array([float(m['dec']) for m in mem])
        sep = [3600 * np.hypot((ra[i] - ra[j]) * np.cos(np.radians(dec[i])), dec[i] - dec[j]) for i in range(len(mem)) for j in range(i)]
        print('\ngroup around MJD %.3f: %d stars, %.1f to %.1f degrees apart on the sky' % (np.mean([float(m['low_mjd']) for m in mem]), len(mem), min(sep) / 3600, max(sep) / 3600))
        skip = np.array([index[int(m['source_id'])] for m in mem])
        band, rest = [], []
        for m in mem[:6]:
            i = index[int(m['source_id'])]
            a, b = np.searchsorted(C['star'], i), np.searchsorted(C['star'], i, side='right')
            lo, hi, tm = float(m['low_um_from']), float(m['low_um_to']), float(m['low_mjd'])
            run = np.where((C["wave"][a:b] >= lo - 6e-4) & (C["wave"][a:b] <= hi + 6e-4) & (abs(C['mjd'][C['img'][a:b]] - tm) < 0.2))[0] + a
            line = []
            for p in run:
                wv, rr = ratios(C, int(C['img'][p]), skip)
                inb = abs(wv - C['wave'][p]) <= 0.015
                band.append(rr[inb]); rest.append(rr[~inb])
                line.append('%.3f um: band %+.1f%% (%d), rest %+.1f%% (%d)' % (C['wave'][p], 100 * (np.median(rr[inb]) - 1) if inb.sum() else np.nan, inb.sum(), 100 * (np.median(rr[~inb]) - 1), (~inb).sum()))
            print('   %s  %s mJy, %s exposures %s%% low, %.2f to %.2f um, x %s, y %s' % (m['source_id'], m['mjy'], m['low_images'], m['low_middle_pct'].lstrip('-'), lo, hi,
                  '/'.join(str(int(v)) for v in rows['x'][run]), '/'.join(str(int(v)) for v in rows['y'][run])))
            print('      other stars on those exposures: ' + '; '.join(line))
        band, rest = np.concatenate(band), np.concatenate(rest)
        print('   all its exposures together: other stars in the same band of the detector %+.1f%% (%d measurements, %.0f%% of them 5%% low or more); stars elsewhere on the images %+.1f%% (%d, %.0f%%)' % (
            100 * (np.median(band) - 1), len(band), 100 * (band < 0.95).mean(), 100 * (np.median(rest) - 1), len(rest), 100 * (rest < 0.95).mean()))


if __name__ == '__main__':
    main()
