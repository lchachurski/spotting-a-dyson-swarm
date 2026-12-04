"""Round 2: flare energies of TIC 176980970 in the TESS band, and orbit numbers for 'What a plateau would imply'."""
import numpy as np
h, c, k, sig = 6.62607e-27, 2.99792e10, 1.38065e-16, 5.67037e-5
T, L = 3257.0, 0.018 * 3.828e33
lam = np.linspace(600e-7, 1000e-7, 4000)
B = 2 * h * c ** 2 / lam ** 5 / np.expm1(h * c / (lam * k * T))
frac = np.pi * np.trapezoid(B, lam) / (sig * T ** 4)
print('== numbers: share of a %.0f K blackbody between 600 and 1000 nm: %.3f; the star in that band: %.2e erg/s' % (T, frac, frac * L))
for ed in (5, 20, 71, 114, 741):
    print('   flare of %4d s: %.1e erg in the band' % (ed, ed * frac * L))
G, M = 6.674e-8, 0.42 * 1.989e33
for d in (2.2e11, 6.1e11, 1.12e12, 2.44e12):
    P = 2 * np.pi * np.sqrt(d ** 3 / (G * M)) / 3600
    print('   d = %.1f million km: orbit %.1f h; 7.5 h is %.1f%% of it; half a turn as seen from the orbit %.2f h; a belt lines up for %.1f%% of observers; 0.38%% of stars as observed = %.1f%% of stars with such a belt'
          % (d / 1e11, P, 100 * 7.5 / P, 0.5 / (1 / 14.68 - 1 / P), 100 * 2.92e10 / d, 0.38 / (2.92e10 / d)))
