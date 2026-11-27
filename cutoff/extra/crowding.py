#!/usr/bin/env python3
"""crowding.py: how many bright stars have little light from neighbours inside the box SPHEREx photometry uses.

SPHEREx pixels are 6.15 arcseconds wide and a star's light is summed over a box of about 31 arcseconds, so the light
of every neighbour inside the box is added to the star's. This script takes 72 small patches of sky spread over all
galactic longitudes and latitudes, lists every Gaia DR3 star in each (down to RP 20.5), and for each star brighter
than G 16 adds up the light of its neighbours within 15 and within 30 arcseconds, as a share of the star's own light
(in Gaia's red band, 0.64 to 1.05 micrometres, the nearest thing Gaia has to SPHEREx's first band).

    python extra/crowding.py fetch     # 72 cone searches at the Gaia archive, about 5 minutes, about 60 MB kept in data_catalogs/
    python extra/crowding.py report    # the table

Each patch stands for the part of the sky around it (60 degrees of longitude times a band of latitude), so the counts
can be scaled to the whole sky. The scaled total is checked against a direct count from a random sample of Gaia.
"""
import csv, glob, io, os, subprocess, sys, time
import numpy as np
from astropy.coordinates import SkyCoord
import astropy.units as u

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = os.path.join(HERE, 'data_catalogs', 'crowding')
TAP = 'https://gea.esac.esa.int/tap-server/tap/sync'
LONS = (20, 80, 140, 200, 260, 320)
BANDS = ((0, 5, 3, 0.07), (5, 11, 8, 0.12), (11, 20, 15, 0.22), (20, 32, 25, 0.35), (32, 52, 40, 0.5), (52, 90, 65, 0.7))   # from, to, centre, cone radius (degrees)
CAP = 50000        # the archive cuts anonymous results at this many rows


def cone(ra, dec, rad):
    q = ("SELECT ra, dec, phot_g_mean_mag, phot_rp_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec), "
         "CIRCLE('ICRS',%.6f,%.6f,%.5f)) AND phot_rp_mean_mag < 20.5" % (ra, dec, rad))
    p = subprocess.run(['curl', '-s', '-m', '300', '-G', TAP, '--data-urlencode', 'REQUEST=doQuery', '--data-urlencode', 'LANG=ADQL', '--data-urlencode', 'FORMAT=csv',
                        '--data-urlencode', 'QUERY=' + q], capture_output=True, text=True)
    if not p.stdout.startswith('ra,'):
        raise IOError(p.stdout[:200])
    return p.stdout


def fetch():
    os.makedirs(CAT, exist_ok=True)
    for l in LONS:
        for b1, b2, bc, rad in BANDS:
            for sign in (1, -1):
                name = os.path.join(CAT, 'l%03d_b%+03d.csv' % (l, sign * bc))
                if os.path.exists(name):
                    continue
                c = SkyCoord(l=l * u.deg, b=sign * bc * u.deg, frame='galactic').icrs
                r = rad
                while True:
                    txt = cone(c.ra.deg, c.dec.deg, r)
                    n = txt.count('\n') - 1
                    if n < CAP:
                        break
                    r *= 0.6                                   # too many stars for one answer: take a smaller patch
                open(name, 'w').write('# l %d b %d radius %.5f\n' % (l, sign * bc, r) + txt)
                print('%s: radius %.3f deg, %d stars' % (os.path.basename(name), r, n), flush=True)
                time.sleep(1)


def report():
    rows = []       # one per bright star: G, share of neighbour light within 15" and 30", weight (stars it stands for)
    for name in sorted(glob.glob(os.path.join(CAT, 'l*_b*.csv'))):
        head = open(name).readline().split()
        l, b, rad = int(head[2]), int(head[4]), float(head[6])
        d = np.genfromtxt(name, delimiter=',', skip_header=2, filling_values=np.nan)
        ra, dec, g, rp = d.T
        c0 = SkyCoord(l=l * u.deg, b=b * u.deg, frame='galactic').icrs
        cd = np.cos(np.radians(c0.dec.deg))
        x, y = (ra - c0.ra.deg) * cd * 3600, (dec - c0.dec.deg) * 3600
        x = (x + 648000) % 1296000 - 648000 if abs(c0.dec.deg) < 85 else x
        inner = (np.hypot(x, y) < rad * 3600 - 30) & (g < 16)
        b1, b2 = next((a, z) for a, z, c, _ in BANDS if c == abs(b))
        cell = 60.0 * (np.sin(np.radians(b2)) - np.sin(np.radians(b1))) * 180 / np.pi          # square degrees this patch stands for
        area = np.pi * (rad - 30 / 3600.0) ** 2
        flux = 10 ** (-0.4 * rp)
        order = np.argsort(x); xs, ys, fs = x[order], y[order], flux[order]
        for i in np.where(inner)[0]:
            lo, hi = np.searchsorted(xs, x[i] - 30), np.searchsorted(xs, x[i] + 30)
            dd = np.hypot(xs[lo:hi] - x[i], ys[lo:hi] - y[i])
            f = fs[lo:hi]
            s15 = f[(dd < 15) & (dd > 1e-6)].sum() / flux[i]; s30 = f[(dd < 30) & (dd > 1e-6)].sum() / flux[i]
            rows.append((g[i], rp[i], s15, s30, cell / area, abs(b)))
    r = np.array(rows)
    g, rp, s15, s30, wt, ab = r.T
    print('%d bright stars in %d patches; scaled to the whole sky: %.1f million with G < 16' % (len(r), len(glob.glob(os.path.join(CAT, 'l*_b*.csv'))), wt.sum() / 1e6))
    print('\nstars over the whole sky, in millions, by brightness and by how much neighbour light falls within 15 arcseconds')
    print('   G brighter than   all     under 20%   under 10%   under 5%   under 2%   | within 30 arcseconds: under 10%   under 5%')
    for m in (11, 12, 13, 14, 15, 16):
        k = g < m
        print('   %2d              %6.2f   %6.2f      %6.2f      %6.2f     %6.2f     |                       %6.2f      %6.2f' % (
            m, wt[k].sum() / 1e6, wt[k & (s15 < .2)].sum() / 1e6, wt[k & (s15 < .1)].sum() / 1e6, wt[k & (s15 < .05)].sum() / 1e6, wt[k & (s15 < .02)].sum() / 1e6,
            wt[k & (s30 < .1)].sum() / 1e6, wt[k & (s30 < .05)].sum() / 1e6))
    print('\nstars in the range the pilot found usable (red magnitude RP from 10.7, where the detector stops overflowing, to a faint limit), in millions')
    print('   RP range        all     under 20%   under 10%   under 5%   under 2%   (neighbour light within 15 arcseconds)')
    for m in (12, 13, 14, 15):
        k = (rp >= 10.7) & (rp < m)
        print('   10.7 to %2d    %6.2f   %6.2f      %6.2f      %6.2f     %6.2f' % (m, wt[k].sum() / 1e6, wt[k & (s15 < .2)].sum() / 1e6, wt[k & (s15 < .1)].sum() / 1e6,
                                                                              wt[k & (s15 < .05)].sum() / 1e6, wt[k & (s15 < .02)].sum() / 1e6))
    k = rp < 10.7
    print('   brighter than 10.7 (overflow): %.2f million' % (wt[k].sum() / 1e6))
    print('\nshare of stars with G < 15 that have under 10% neighbour light within 15 arcseconds, by distance from the plane of the Milky Way')
    for b1, b2, bc, _ in BANDS:
        k = (ab == bc) & (g < 15)
        print('   %2d to %2d degrees: %5.1f%% of %.2f million' % (b1, b2, 100 * wt[k & (s15 < .1)].sum() / wt[k].sum(), wt[k].sum() / 1e6))


if __name__ == '__main__':
    {'fetch': fetch, 'report': report}[sys.argv[1]]()
