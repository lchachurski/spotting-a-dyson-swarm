#!/usr/bin/env python3
"""Two rough checks for the owner's question of 30 November 2026 (notes/questions.md, 3):
would a reflex of only part of the swarm fit the 14 big flares of TIC 176980970, and after what share of the
flares we see would a reflex that follows the gas cloud show in our line of sight?

Run:  flarestack/.venv/bin/python flarestack/extra/subset_check.py      (a few seconds, reads nothing)

1. A simple simulation (Monte Carlo). Numbers from the paper, Table 5: mean excess 1370 +- 350 ppm at 3 to
   7.5 hours over 14 flares; chi-square 13.4 (13 degrees of freedom) for one common level in every flare.
   Each trial gives a step to a random share p of 14 flares (height 1370/p, so the average stays 1370), adds
   noise, and asks whether the 14 values scatter as little as observed. Trials are kept when their average is
   within one error of 1370. Rough: the same noise is taken for every flare.
2. Geometry. A cloud that leaves the flare's place straight outward in a cone of full width w covers our line
   of sight when the flare sits within w/2 of the middle of the star's face. Share of flares for which it
   does: 1 - cos(w/2) if flares are spread evenly over the side we see; sin^2(w/2) if they are counted by how
   bright they look from here (a flat bright patch seen at a slant looks fainter). The widths are the Sun's,
   from memory, not looked up.
"""
import numpy as np

rng = np.random.default_rng(3)
h, n, err_mean, chi_obs = 1370.0, 14, 350.0, 13.4
sig = err_mean * np.sqrt(n)
N = 400000
print('1. TIC 176980970: a step after only a share of its 14 big flares')
for p in (1.0, 0.75, 0.5, 0.33, 0.25, 0.13):
    carry = rng.random((N, n)) < p
    x = carry * (h / p) + rng.normal(0, sig, (N, n))
    m = x.mean(1)
    keep = np.abs(m - h) <= err_mean
    chi = ((x - m[:, None]) ** 2).sum(1) / sig ** 2
    print('   step after %3.0f%% of the flares (%5.0f ppm when present): scatter as small as observed in %5.2f%% of %d trials' % (
        100 * p, h / p, 100 * np.mean(chi[keep] <= chi_obs), keep.sum()))

print('2. A cloud aimed at our line of sight')
for w in (60, 90, 120):
    a = np.radians(w / 2)
    print('   cone %3d degrees wide: %2.0f%% of the flares on the side we see, %2.0f%% counted by how bright they look' % (
        w, 100 * (1 - np.cos(a)), 100 * np.sin(a) ** 2))

print('3. Panels used up if each of the 14 flares cost a step for good: %.1f%% to %.1f%% of the star\'s light' % (14 * 0.13, 14 * 0.16))
