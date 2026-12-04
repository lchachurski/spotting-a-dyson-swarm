#!/usr/bin/env python3
"""reflected_light.py: collectors that REFLECT the light they cannot use: what does a distant observer see, who does not
resolve the swarm from its star? (test 09 of idea 3, point 1.1 of the advocate)

    cd cutoff && ../flarestack/.venv/bin/python -B extra/advocate/reflected_light.py

Setting. Flat collectors far from the star compared with its radius, each facing the star. Blueward of the cutoff they absorb.
Redward they reflect all of it, diffusely (as a matt surface does: brightness the same from every side, so the light sent in a
direction goes with the cosine of the angle to the collector's normal; Lambert's law). The swarm is either a full shell with
covering fraction f, or a belt between latitudes -h and +h in which a fraction tau of every line of sight is covered.

For an observer at latitude b above the plane of the belt:
  direct light       dimmed by f_los (tau inside the belt, 0 outside), at every wavelength;
  reflected light    redward only: r(b) = tau/pi * integral over the belt of max(0, -r.o) dOmega, in units of the star's own light,
                     where r is the direction from the star to a collector and o the direction to the observer
                     (collectors behind the star show their lit side; those in front show their back);
  step               blue = 1 - f_los, red = 1 - f_los + r, step = 1 - blue/red.
A collector that lets the light pass instead gives red = 1 and step = f_los.

Checks printed: the shell must give r = f at every latitude (symmetry); the mean of r over all directions must equal the share
of the star's light the swarm takes (energy); a thin belt must give r = share x (4/pi) x cos b.
Pure numerics, no data. Second-order effects left out: light reflected twice, reflected light blocked by the near side of the swarm.
"""
import numpy as np

NB, NP = 1440, 2880
beta = (np.arange(NB) + 0.5) / NB * np.pi - np.pi / 2          # latitude of a collector
phi = (np.arange(NP) + 0.5) / NP * 2 * np.pi
dOm = (np.pi / NB) * (2 * np.pi / NP) * np.cos(beta)[:, None] * np.ones(NP)[None, :]
CB, SB = np.cos(beta)[:, None], np.sin(beta)[:, None]
CP = np.cos(phi)[None, :]


def refl(h_deg, tau, b_deg):
    """Reflected light toward latitude b, in units of the star's light, for a belt of half-height h (90 = shell)."""
    b = np.radians(b_deg)
    mu = -(CB * np.cos(b) * CP + SB * np.sin(b))                # -r.o
    inside = (abs(beta) <= np.radians(h_deg))[:, None]
    return tau / np.pi * float((np.maximum(mu, 0) * dOm * inside).sum())


LATS = (0, 5, 10, 20, 30, 45, 60, 90)
print('1. FULL SHELL, covering fraction f = 0.15')
print('   reflected light by latitude of the observer: ' + '  '.join('%d deg: %.4f' % (b, refl(90, 0.15, b)) for b in LATS))
print('   so red = 1 - f + r = %.4f, blue = %.2f, step = %.1f%%; a collector that lets the light pass gives %.1f%%' % (1 - 0.15 + refl(90, 0.15, 0), 0.85, 100 * (1 - 0.85 / (1 - 0.15 + refl(90, 0.15, 0))), 15.0))

print('\n2. BELTS, tau = 0.15 inside the belt (step in percent; "pass" = collectors that let the light through, "reflect" = diffuse reflectors)')
print('   half-height  share of the star\'s light taken | observer at latitude: ' + '   '.join('%2d deg       ' % b for b in LATS))
for h in (2, 5, 10, 20, 30, 45, 60, 90):
    share = 0.15 * np.sin(np.radians(h))
    cells = []
    for b in LATS:
        flos = 0.15 if b <= h else 0.0
        r = refl(h, 0.15, b)
        cells.append('%4.1f / %4.1f' % (100 * flos, 100 * (1 - (1 - flos) / (1 - flos + r))))
    # energy: mean of r over all directions of the observer (weights cos b)
    bb = np.linspace(-89.9, 89.9, 181); wts = np.cos(np.radians(bb)); mean_r = float(np.sum([refl(h, 0.15, x) for x in bb] * wts) / wts.sum())
    print('   %2d deg       %.4f (mean of r over all directions %.4f) | pass / reflect: %s' % (h, share, mean_r, '   '.join(cells)))
print('   thin belt, check of the formula r = share x (4/pi) x cos b: h = 2 deg, b = 0: numeric %.5f, formula %.5f; b = 60: %.5f, %.5f'
      % (refl(2, 0.15, 0), 0.15 * np.sin(np.radians(2)) * 4 / np.pi, refl(2, 0.15, 60), 0.15 * np.sin(np.radians(2)) * 4 / np.pi * 0.5))

print('\n3. WHERE THE REFLECTED LIGHT GOES')
for d_over_R in (10, 20, 50, 215):
    wide = 2 * np.degrees(np.arcsin(1 / d_over_R))
    print('   collector at %3d stellar radii (for the Sun: %.2f au): a diffuse reflector sends %.2f%% of what it reflects back onto the star. The star is %.1f degrees wide from there: a flat mirror sends all of it back when it faces the star exactly, %.0f%% when it is off by a quarter of that width (%.2f degrees), nothing when off by half the width'
          % (d_over_R, d_over_R * 0.00465, 100 / d_over_R ** 2, wide, 100 * (2 * np.pi / 3 - np.sqrt(3) / 2) / np.pi, wide / 4))
print('   (a flat mirror off by an angle e sends the star\'s image 2e away; the share that falls back on the star is the overlap of two equal discs, 39% when their centres are one radius apart)')
