#!/usr/bin/env python3
"""Do two stars show the same burst at the same time? (the advocate's remark of round 1, refused in round 2, round 3)

K05896.01 is one of the two objects above the threshold; its third transit carries the whole score, and the light curve
shows a burst of points there. The advocate said that K05775.01, whose third transit falls 0.18 days later, shows the
same burst. The light curves are not on disk, but two pictures of them are (made on 14 November 2026 for test 01):
out_look/K05896.01_epochs.png and out_look/K05775.01_epochs.png. This reads the points back from the lowest panel of
each picture (the third transit) and puts them on the mission's clock, with each planet's mid-transit time from the
catalogue. Reading accuracy: about one pixel, 0.01 to 0.02 days and 40 ppm.

    ../flarestack/.venv/bin/python -B extra/advocate/burst_in_pictures.py
"""
import csv, os
import numpy as np
import matplotlib.image as mi
from scipy import ndimage

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
cat = {r['kepoi_name']: r for r in csv.DictReader(open(os.path.join(HERE, 'data_catalogs', 'koi_cumulative.csv')))}
XT = {'K05775.01': [-3, -2, -1, 0, 1, 2, 3], 'K05896.01': [-1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5]}      # the labels under the lowest panel
YT = [6000, 4000, 2000, 0, -2000]                                                                       # the labels beside it, top to bottom


def runs(mask):
    """Middle of each run of True values."""
    idx = np.flatnonzero(mask)
    if not len(idx):
        return []
    cut = np.flatnonzero(np.diff(idx) > 1)
    return [float(g.mean()) for g in np.split(idx, cut + 1)]


def read(koi):
    a = mi.imread(os.path.join(HERE, 'out_look', koi + '_epochs.png'))[..., :3] * 255
    dark = (a < 90).all(axis=2)
    rows = runs(dark.sum(axis=1) > 0.6 * a.shape[1])                    # the frames' horizontal lines: top and bottom of three panels
    cols = runs(dark.sum(axis=0) > 0.45 * a.shape[0])                   # the frames' vertical lines
    assert len(rows) == 6 and len(cols) == 2, (koi, rows, cols)
    top, bot, left, right = int(round(rows[4])), int(round(rows[5])), int(round(cols[0])), int(round(cols[1]))
    ink = (a < 140).all(axis=2)
    xt = runs(ink[bot + 1, left - 2:right + 3]); yt = runs(ink[top - 2:bot + 3, left - 1])       # the tick marks: two pixels long, outside the frame
    xt = [v + left - 2 for v in xt]; yt = [v + top - 2 for v in yt]
    assert len(xt) == len(XT[koi]) and len(yt) == len(YT), (koi, xt, yt)
    px = np.polyfit(xt, XT[koi], 1); py = np.polyfit(yt, YT, 1)
    out = {}
    for name, m in (('less processed', (a[..., 0] > 150) & (a[..., 1] < 150) & (a[..., 2] < 110)), ('standard', (a[..., 2] > 140) & (a[..., 0] < 110))):
        m = m.copy(); m[:top + 1] = False; m[bot:] = False; m[:, :left + 1] = False; m[:, right:] = False
        lab, n = ndimage.label(m)
        cen = ndimage.center_of_mass(m, lab, range(1, n + 1))
        out[name] = sorted((float(np.polyval(px, c[1])), float(np.polyval(py, c[0]))) for c in cen)
    return out, abs(px[0]), abs(py[0])


if __name__ == '__main__':
    best = {}
    for koi in ('K05896.01', 'K05775.01'):
        c = cat[koi]
        mid = float(c['koi_time0bk']) + 2 * float(c['koi_period'])
        pts, dx, dy = read(koi)
        print('%s (star %s, magnitude %s): third transit at day %.3f of the mission\'s count; transit length %.1f h; one pixel = %.3f days, %.0f ppm' % (
            koi, c['kepid'], c['koi_kepmag'], mid, float(c['koi_duration']), dx, dy))
        for name in ('less processed', 'standard'):
            p = np.array(pts[name])
            far = p[(np.abs(p[:, 0]) > 1.0)] if koi == 'K05896.01' else p[(np.abs(p[:, 0]) > 1.0) & (np.abs(p[:, 0]) < 1.5)]
            print('   %-15s %3d points read; scatter away from the transit (1 to 1.5 days from it): %.0f ppm' % (name + ':', len(p), far[:, 1].std()))
            out = p[(np.abs(p[:, 1]) > 1500) & (np.abs(p[:, 0]) < 1.0)]
            for dt, v in out:
                print('      %+.2f days from mid-transit = day %.2f: %+5.0f ppm' % (dt, mid + dt, v))
            hi = out[out[:, 1] > 1500]
            if len(hi):
                best[(koi, name)] = (mid + hi[np.argmax(hi[:, 1]), 0], hi[:, 1].max(), mid + hi[:, 0].min(), mid + hi[:, 0].max())
    print('\nthe highest point and the span of the points above +1,500 ppm, on the mission\'s clock')
    for (koi, name), (tmax, vmax, t1, t2) in best.items():
        print('   %s, %-15s highest %+5.0f ppm at day %.2f; points above +1,500 ppm from day %.2f to %.2f' % (koi, name + ':', vmax, tmax, t1, t2))
