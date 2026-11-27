#!/usr/bin/env python3
"""eclipse_check.py: does a star's brief dimming in the SPHEREx images fall on an eclipse that TESS saw?

    python -I extra/eclipse_check.py cap3 3982980974697858048 7.107 <TESS cutout .fits> [more cutouts ...]

The third argument is a first guess of the period in days. The TESS cutouts are small pixel files around the star
from the TESS archive (the test note gives the command that fetches them). From them comes the star's brightness
(3 x 3 pixels, sky from the outer ring of the cutout), each point against the middle brightness of the 1.5 days
around it. The period is then refined around the guess by folding the TESS record so that its eclipses line up
best, and the moment of the deepest eclipse is taken as the start of the fold.

Every SPHEREx image of the star that the search kept is then placed on that fold. Its time is moved to the centre
of the solar system, as TESS times are. Printed side by side: what SPHEREx measured against the star's own smooth
curve, and what TESS saw at that point of the orbit.

Written on 18 November 2026 for the second look at three stars whose score came from a few low images.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P, step
import search2

BINS = 400


def tess(paths):
    """Time (MJD at the centre of the solar system) and brightness against the running middle, all cutouts together."""
    from astropy.io import fits
    T, R = [], []
    for path in paths:
        with fits.open(path) as h:
            d = h[1].data
            t, f, q = np.array(d['TIME'], float), np.array(d['FLUX'], float), np.array(d['QUALITY'])
        ny, nx = f.shape[1:]
        ring = np.ones((ny, nx), bool); ring[1:-1, 1:-1] = False
        sky = np.nanmedian(f[:, ring], axis=1)
        ap = np.nansum(f[:, ny // 2 - 1:ny // 2 + 2, nx // 2 - 1:nx // 2 + 2], axis=(1, 2)) - 9 * sky
        ok = (q == 0) & np.isfinite(t) & np.isfinite(ap) & (ap > 0)
        ok &= sky < 3 * np.nanmedian(sky[ok])                      # stretches of scattered light give false dips
        t, ap = t[ok], ap[ok]
        n = max(int(1.5 / np.median(np.diff(t))) | 1, 5)
        pad = np.pad(ap, n // 2, mode='edge')
        run = np.array([np.median(pad[i:i + n]) for i in range(len(ap))])
        T.append(t + 56999.5); R.append(ap / run - 1)
    return np.concatenate(T), np.concatenate(R)


def spread_of_fold(t, r, period):
    b = np.minimum((((t - t[0]) / period) % 1 * BINS).astype(int), BINS - 1)
    n = np.bincount(b, minlength=BINS); s = np.bincount(b, r, BINS); s2 = np.bincount(b, r * r, BINS)
    return float(np.sum(s2 - s * s / np.maximum(n, 1)))


def fold(t, r, period, t0):
    ph = ((t - t0) / period) % 1
    b = np.minimum((ph * BINS).astype(int), BINS - 1)
    return ph, np.array([np.median(r[b == i]) if (b == i).sum() else np.nan for i in range(BINS)])


def main():
    name, sid, guess, paths = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), sys.argv[4:]
    t, r = tess(paths)
    grid = guess * (1 + np.linspace(-0.004, 0.004, 16001))
    period = float(grid[int(np.argmin([spread_of_fold(t, r, p) for p in grid]))])
    ph, curve = fold(t, r, period, t[0])
    low = int(np.nanargmin(curve))
    near = np.array([(low + d) % BINS for d in range(-8, 9)]); wgt = np.clip(-curve[near], 0, None); wgt[~np.isfinite(wgt)] = 0
    t0 = t[0] + period * ((low + 0.5 + float(np.sum(wgt * np.arange(-8, 9)) / np.sum(wgt))) / BINS)
    ph, curve = fold(t, r, period, t0)
    centre = (np.arange(BINS) + 0.5) / BINS
    away = (centre > 0.15) & (centre < 0.85)
    sec = int(np.nanargmin(np.where(away, curve, np.inf)))
    width = lambda c: 24 * period * float(np.sum((abs((centre - c + 0.5) % 1 - 0.5) < 0.1) & (curve < -0.02))) / BINS
    first = min(curve[0], curve[-1])
    print('TESS: %d points from MJD %.0f to %.0f. Period %.5f days. Deepest eclipse %.1f%% (about %.1f hours long); the other eclipse %.1f%% at %.3f of the period (about %.1f hours)' % (
        len(t), t.min(), t.max(), period, 100 * first, width(0.0), 100 * curve[sec], centre[sec], width(centre[sec])))

    from astropy.time import Time
    from astropy.coordinates import SkyCoord, EarthLocation
    import astropy.units as u
    cat = P.load_catalogue(name)
    search2.init(name)
    rows, img = search2._G['rows'], search2._G['img']
    i = np.where(cat['source_id'] == sid)[0][0]
    a, b = np.searchsorted(rows['star'], i), np.searchsorted(rows['star'], i, side='right')
    rr = rows[a:b]
    det, mjd = img['det'][rr['img']], img['mjd'][rr['img']]
    k, _ = search2.clean(rr, det)
    w, f = rr['wave'].astype(float), rr['f5'].astype(float)
    o = step.fit(w[k], f[k], det[k].astype(float))
    x = (np.log(w) - np.log(1.1)) / 0.4
    model = o['med'] * (sum(o['coef'][j] * x ** j for j in range(step.ORDER + 1)) + o['coef'][step.ORDER + 1] * (det == 2))
    rel = f / model - 1
    tm = Time(mjd, format='mjd', scale='utc', location=EarthLocation.from_geocentric(0, 0, 0, unit=u.m))
    tb = (tm.tdb + tm.light_travel_time(SkyCoord(float(cat['ra'][i]) * u.deg, float(cat['dec'][i]) * u.deg), 'barycentric')).mjd
    sp = ((tb - t0) / period) % 1
    pred = np.array([np.median(r[abs((ph - p + 0.5) % 1 - 0.5) < 0.004]) if (abs((ph - p + 0.5) % 1 - 0.5) < 0.004).sum() >= 3 else np.nan for p in sp])
    cycles = (tb[k].mean() - t.max()) / period
    print('SPHEREx: %d kept images, MJD %.0f to %.0f, that is %.0f turns of the pair after the last TESS point' % (k.sum(), mjd[k].min(), mjd[k].max(), cycles))
    print('    MJD          um      point of the orbit   TESS saw there   SPHEREx measured')
    inside = k & (pred < -0.03)
    for j in np.argsort(mjd):
        if k[j] and (pred[j] < -0.03 or rel[j] < -0.08):
            print('   %10.4f  %6.3f        %5.3f            %+6.1f%%          %+6.1f%%' % (mjd[j], w[j], sp[j], 100 * pred[j], 100 * rel[j]))
    out = k & ~inside & np.isfinite(pred)
    print('images that TESS puts inside an eclipse (3%% or deeper): %d, SPHEREx median %+.1f%%; all other kept images: %d, median %+.1f%%, spread %.1f%%, lowest %+.1f%%' % (
        inside.sum(), 100 * np.median(rel[inside]) if inside.sum() else np.nan, out.sum(), 100 * np.median(rel[out]), 100 * 1.4826 * np.median(abs(rel[out] - np.median(rel[out]))), 100 * rel[out].min()))


if __name__ == '__main__':
    main()
