#!/usr/bin/env python3
"""infrared_directions.py: from which directions would the infrared drop of a swarm be seen? (3 December 2026)

    cd flarestack && .venv/bin/python -B extra/infrared_directions.py

The step in visible light needs collectors between the star and the observer: a belt at distance d crosses the disk for
about R_star/d of all observers. The swarm's own thermal emission comes from all of its collectors, in front of the star or
not, and a distant observer does not separate it from the star. When the collectors turn edge-on they intercept less, cool
within a minute and emit less, so the drop in infrared light is as deep as the emission that reached the observer before.
This script asks how that emission depends on the observer's direction.

Setting (the model of section 7.2 of the paper): flat black sheets, each facing the star, each radiating from both faces at
one temperature, each face as a matt surface (Lambert's law: the light sent in a direction goes with the cosine of the angle
to the face's normal). A sheet that absorbs the power P then sends P |n.o| / (2 pi) per steradian toward the direction o,
where n is the direction from the star to the sheet. A source that sent the same power equally in all directions would send
P / (4 pi). The swarm is a belt between latitudes -h and +h, equally dense inside, or a full shell (h = 90).

Printed: R(b) = light sent toward latitude b, divided by what an equally-in-all-directions source of the same power sends.
Checks: the shell must give 1 at every latitude; the mean of R over all directions must be 1 (energy); a thin belt must give
(4/pi) cos b. Left out: sheets hidden behind the star (a share of about (R_star/d)^2 / 4), sheets hiding each other.
Pure geometry, no data.
"""
import numpy as np

NB, NP = 1440, 2880
beta = (np.arange(NB) + 0.5) / NB * np.pi - np.pi / 2            # latitude of a sheet
phi = (np.arange(NP) + 0.5) / NP * 2 * np.pi
dOm = (np.pi / NB) * (2 * np.pi / NP) * np.cos(beta)[:, None] * np.ones(NP)[None, :]
CB, SB, CP = np.cos(beta)[:, None], np.sin(beta)[:, None], np.cos(phi)[None, :]


def R(h_deg, b_deg):
    """Light toward latitude b from a belt of half-height h, over that of an isotropic source of the same power."""
    b = np.radians(b_deg)
    mu = np.abs(CB * np.cos(b) * CP + SB * np.sin(b))            # |n.o|
    inside = (np.abs(beta) <= np.radians(h_deg))[:, None]
    power = float((dOm * inside).sum())                           # in units of (power per steradian of sky seen from the star)
    return float((2 * mu * dOm * inside).sum()) / power           # [sum P |n.o| / (2 pi)] / [sum P / (4 pi)]


LATS = (0, 10, 20, 30, 45, 60, 75, 90)
print('R(b): light toward latitude b, relative to a source of the same power that shines equally in all directions')
print('   half-height of the belt | b = ' + '  '.join('%5d' % b for b in LATS) + ' | mean over all directions | share of directions with R at least half of R(0)')
bb = np.linspace(-89.95, 89.95, 1800); w = np.cos(np.radians(bb))
for h in (2, 10, 30, 60, 90):
    row = [R(h, b) for b in LATS]
    curve = np.array([R(h, x) for x in bb[::10]]); ww = w[::10]
    mean = float((curve * ww).sum() / ww.sum())
    half = float(ww[curve >= 0.5 * R(h, 0)].sum() / ww.sum())
    print('   %2d deg%s | ' % (h, ' (shell)' if h == 90 else '        ') + '       ' + '  '.join('%5.3f' % x for x in row) + ' | %.4f | %.0f%%' % (mean, 100 * half))
print('   thin belt, expectation (4/pi) cos b:  ' + '  '.join('%5.3f' % (4 / np.pi * np.cos(np.radians(b))) for b in LATS))
h = 2.0
print('   closed form for a belt, observer in the plane: (2/pi) (h + sin h cos h) / sin h = %.4f for h = 2 deg, %.4f for 10 deg, %.4f for 30 deg'
      % tuple((2 / np.pi) * (np.radians(x) + np.sin(np.radians(x)) * np.cos(np.radians(x))) / np.sin(np.radians(x)) for x in (2, 10, 30)))

print('\nWhat it means for the numbers of section 7.2 (a swarm in all directions gives 15%, 7.6%, 2.7% of the star\'s light at 12 micrometres for 300, 600, 1000 K)')
for cover in (0.035,):
    hh = np.degrees(np.arcsin(cover))
    r0, r30, r60 = R(hh, 0), R(hh, 30), R(hh, 60)
    print('   belt that covers %.1f%% of the sky (half-height %.2f deg): it takes %.1f%% of what a shell of the same density takes, one part in %.0f' % (100 * cover, hh, 100 * cover, 1 / cover))
    print('   seen from its plane: %.3f x %.1f%% = %.2f%% of the shell\'s drop, one part in %.1f;  from 30 deg: one in %.1f;  from 60 deg: one in %.1f'
          % (r0, 100 * cover, 100 * cover * r0, 1 / (cover * r0), 1 / (cover * r30), 1 / (cover * r60)))
    for T, shell in ((300, 15.0), (600, 7.6), (1000, 2.7)):
        print('      %4d K: shell %.1f%%; belt seen from its plane %.2f%%, from 30 deg %.2f%%, from 60 deg %.2f%%' % (T, shell, shell * cover * r0, shell * cover * r30, shell * cover * r60))

print('\nWho sees what')
print('   the step in visible light: observers within about R_star/d of the plane of a belt: 13% of all directions at 2.2 million km, 1.2% at 24 million km (the paper, section 7.2)')
print('   the infrared drop of a thin belt of flat sheets: every direction but the poles; at least half of the in-plane depth for |b| < 60 deg, which is sin 60 = %.1f%% of all directions' % (100 * np.sin(np.radians(60))))
print('   ratio: %.0f to %.0f times as many directions' % (np.sin(np.radians(60)) / 0.13, np.sin(np.radians(60)) / 0.012))


# ---------------------------------------------------------------- the net change in the infrared, with the star's own uncovered light
# Added the same evening. Collectors that turn edge-on uncover a share f of the disk, and the star's own light rises by f at
# every wavelength (if the collectors block all colours alike). The swarm's emission g is lost at the same time. The net
# change at a wavelength is f - g for an observer who sees the step, and -g for one who does not. Same formulas and the
# same numbers of TIC 176980970 as paper/paper_numbers.py (f = 0.1258%, 3257 K, 0.42 solar radii, blackbodies).
def planck_ratio(lam_um, t1, t2):
    x1, x2 = 14387.77 / (lam_um * t1), 14387.77 / (lam_um * t2)
    return np.expm1(x2) / np.expm1(x1)


def ir_excess(f, tstar, tc, lam_um):
    return f * planck_ratio(lam_um, tc, tstar) * (tstar / tc) ** 4


F, TS, RS = 0.001258, 3257.0, 0.42 * 695700.0
print('\nNET CHANGE in the infrared while the collectors are turned, TIC 176980970 as the example (f = %.4f%%); minus = fainter' % (100 * F))
print('   the uncovered star adds +%.3f%% at every wavelength for an observer who sees the step' % (100 * F))
for lam in (4.6, 7.7, 12.0, 21.0):
    print('   at %.1f micrometres' % lam)
    for tc in (1000.0, 600.0, 300.0):
        d = RS * (TS / (tc * 2 ** 0.25)) ** 2                    # where a flat black sheet that radiates from both sides has this temperature
        s = RS / d                                               # sky share of a belt as tall as the stellar disk
        hh = np.degrees(np.arcsin(s))
        g = 100 * ir_excess(F, TS, tc, lam)                      # a swarm in all directions, percent of the star's light
        gb = [g * s * R(hh, b) for b in (0, 30, 60)]
        print('      %4d K, %4.1f million km | all directions: emission %6.3f%%, net %+7.3f%% | belt as tall as the disk (%.1f%% of the sky): emission toward its plane %.3f%%, net %+.3f%% (%.1f x the step); seen from 30 deg %+.3f%%, from 60 deg %+.3f%% (no step there)'
              % (tc, d / 1e6, g, 100 * F - g, 100 * s, gb[0], 100 * F - gb[0], (gb[0] - 100 * F) / (100 * F), -gb[1], -gb[2]))
print('   the belt of 3.5% of the sky at 12 micrometres, seen from its plane: ' + ', '.join('%d K: emission %.3f%%, net %+.3f%%' % (tc, 100 * ir_excess(F, TS, tc, 12.0) * 0.035 * R(np.degrees(np.arcsin(0.035)), 0), 100 * F - 100 * ir_excess(F, TS, tc, 12.0) * 0.035 * R(np.degrees(np.arcsin(0.035)), 0)) for tc in (1000.0, 600.0, 300.0)))
print('   smallest sky share for which the net change in the plane is a drop at 12 micrometres (flat sheets, thin belt): ' + ', '.join('%d K: %.1f%%' % (tc, 100 * F / (ir_excess(F, TS, tc, 12.0) * 4 / np.pi)) for tc in (1000.0, 600.0, 300.0)))
