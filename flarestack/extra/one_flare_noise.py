#!/usr/bin/env python3
"""one_flare_noise.py: how well ONE flare of TIC 176980970 is measured, and what timing the end of its excess would say.
(For the closing section of the paper on idea 1; written on 4 December 2026 on the owner's question.)

    cd flarestack && .venv/bin/python -I extra/one_flare_noise.py > ../paper/one_flare_noise.txt

Part 1, the noise of one flare. The star's 150 flare-free curves (saved with the search: out_v3/tess_176980970.npz, the long
window, 10-minute bins from 8 hours before to 20 hours after a random epoch, built exactly as the curves around flares are)
give the scatter of any quantity measured on one flare. For each quantity the scatter is set against what it would be if
the 10-minute bins were independent of each other ("uncorrelated": what photon noise, sky noise and read noise give). What
is left over is correlated from bin to bin: the star's own variability, and what the instrument and the detrending leave.
The two cannot be told apart in these data.

Part 2, a telescope for one star. Inputs from the notes of 24 November 2026 (measured there in seven 2-minute files of the
star): TESS collects 779 electrons a second from the star through a lens about 10 cm wide, with 307 electrons a second of
sky in its four pixels of 21 arc seconds; one 2-minute point scatters by 0.68%. A mirror of diameter D with TESS's yield per
square centimetre, a tenth of it shadowed, and pixels fine enough to make the sky negligible, gives photon noise only.

Part 3, the forecast. A region on the equator of a star seen equator-on is in view for half a rotation. If it flares at a
random moment of its passage, the time it stays in view after the flare is uniform between zero and half a rotation. The
chance that the light of one flare lasts to within w hours of half a rotation is then w / (P/2); for k flares it is that
to the k-th power. Checked here by drawing random flares. This is the chance of an observation under ONE model (equator,
equator-on, random moments); a region at high latitude or a loop above the surface stays in view and is not covered by it.
"""
import os, sys
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import flarestack as fs

z = np.load(os.path.join(HERE, 'out_v3', 'tess_176980970.npz'))
Rn = fs.unpack(z['long_null']); lag = np.arange(Rn.shape[1]) / 6.0 - 8.0
sd10 = np.nanstd(Rn, axis=0)
ppm = lambda x: 1e6 * x


def mean(a, b):
    return np.nanmean(Rn[:, (lag > a) & (lag <= b)], axis=1)


def nb(a, b):
    return int(((lag > a) & (lag <= b)).sum())


print('PART 1. ONE FLARE OF TIC 176980970 (T = 13.28), from its %d flare-free curves' % len(Rn))
print('   one 2-minute point scatters by %.0f ppm; one 10-minute bin of the curves by %.0f ppm (middle value over the bins)' % (ppm(np.median(z['long_sig'])), ppm(np.nanmedian(sd10))))
print('   %-52s %10s %14s %12s' % ('quantity measured on one flare', 'scatter', 'uncorrelated', 'correlated'))
rows = [('mean of one hour, 3 to 4 h', mean(3, 4), 1 / np.sqrt(nb(3, 4))), ('mean of one hour, 5 to 6 h', mean(5, 6), 1 / np.sqrt(nb(5, 6))), ('mean of one hour, 6 to 7 h', mean(6, 7), 1 / np.sqrt(nb(6, 7))),
        ('one hour minus the next (6.5-7.5 minus 7.5-8.5 h)', mean(6.5, 7.5) - mean(7.5, 8.5), np.sqrt(1 / nb(6.5, 7.5) + 1 / nb(7.5, 8.5))),
        ('the plateau, mean of 3 to 7.5 h', mean(3, 7.5), 1 / np.sqrt(nb(3, 7.5))),
        ('3 to 7.5 h minus 7.5 to 12 h (the test on new flares)', mean(3, 7.5) - mean(7.5, 12), np.sqrt(1 / nb(3, 7.5) + 1 / nb(7.5, 12))),
        ('5.25 to 7.5 h (the row of the eight flares)', mean(5.25, 7.5), 1 / np.sqrt(nb(5.25, 7.5)))]
keep = {}
for lab, v, k in rows:
    s = ppm(np.nanstd(v)); w = ppm(np.nanmedian(sd10)) * k; c = np.sqrt(max(s ** 2 - w ** 2, 0.0)); keep[lab] = (s, w, c)
    print('   %-52s %6.0f ppm %10.0f ppm %8.0f ppm' % (lab, s, w, c))
s, w, c = keep['3 to 7.5 h minus 7.5 to 12 h (the test on new flares)']
print('   the excess is 1340 ppm in that last-but-one measure (plateau model) against 560 ppm for the fitted decay: a difference of 780 ppm')
print('   flares needed to separate the two by 2 and 3 standard deviations: now %.0f and %.0f; with the uncorrelated noise gone %.0f and %.0f'
      % ((2 * s / 780) ** 2, (3 * s / 780) ** 2, (2 * c / 780) ** 2, (3 * c / 780) ** 2))
s8, w8, c8 = keep['5.25 to 7.5 h (the row of the eight flares)']
print('   eight flares at 5.25 to 7.5 h: error %.3f%% now (the paper has 0.06%%); %.3f%% with the uncorrelated noise gone' % (s8 / np.sqrt(8) / 1e4, c8 / np.sqrt(8) / 1e4))

print('\nPART 2. A TELESCOPE FOR ONE STAR (photon noise only; inputs from the notes of 24 November)')
star, sky, point = 779.0, 307.0, 0.0068
print('   TESS: %.0f electrons a second from the star, %.0f from the sky; one 2-minute point %.2f%%, so one hour %.3f%% if points are independent' % (star, sky, 100 * point, 100 * point / np.sqrt(30)))
for D in (10, 20, 30, 45):
    e = 0.9 * star * (D / 10.0) ** 2
    print('   mirror of %2d cm: %6.0f electrons a second; photon noise per hour %.3f%%, per 10 minutes %.3f%%' % (D, e, 100 / np.sqrt(e * 3600), 100 / np.sqrt(e * 600)))

print('\nPART 3. TIMING THE END OF THE EXCESS FLARE BY FLARE: a region that rotates with the star against a hold of fixed length')
P = 14.68; half = P / 2
rng = np.random.default_rng(4)
left = rng.uniform(0, half, 2_000_000)                       # hours the region stays in view after a flare at a random moment of its passage
for wdw in (0.34, 0.5, 1.0):
    p1 = wdw / half
    print('   light lasting to within %.2f h of half a rotation (%.2f h): chance %.4f for one flare (drawn: %.4f); two flares %.1e; three %.1e; fourteen %.1e'
          % (wdw, half, p1, np.mean(left >= half - wdw), p1 ** 2, p1 ** 3, p1 ** 14))
print('   mean time left in view: %.2f h (drawn: %.2f h)' % (half / 2, left.mean()))
