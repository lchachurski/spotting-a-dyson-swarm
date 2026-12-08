"""profiles.py: flare shapes other than Davenport's template, for the switch FLARESTACK_TEMPLATE of afterglow.py.
(Test 16, 7 December 2026.)

The average profiles of Pietras et al. 2022 (ApJ 935, 143; arXiv:2207.11039, Table 2), each a sum of one or two
profiles of Gryciuk et al. 2017 (a Gaussian heating function of centre B and width C convolved with an exponential
decay of rate D), with time in units of the full width at half maximum:
    pietras_one     one profile                  A 3.02  B 1.55  C 0.26  D 1.11
    pietras_oneB    two profiles, one B          A 5.08  B 1.68  C 0.11  D 9.65   plus   A 2.15  B 1.68  C 0.30  D 0.94
    pietras_B1B2    two profiles, B1 and B2      A 3.96  B 1.64  C 0.22  D 3.94   plus   A 0.65  B 1.81  C 0.81  D 0.84
get(name) returns the profile normalised to 1 at its peak as a function of the time after the peak in units of its
own FWHM (the role of Davenport's decay in afterglow.py), and k, the area under the normalised profile in the same
units (afterglow.py takes a flare's width as ED / (k A); k is 1.8 for Davenport's template).
"""
import numpy as np
from scipy.special import erf

PIETRAS = {'pietras_one': [(3.02, 1.55, 0.26, 1.11)],
           'pietras_oneB': [(5.08, 1.68, 0.11, 9.65), (2.15, 1.68, 0.30, 0.94)],
           'pietras_B1B2': [(3.96, 1.64, 0.22, 3.94), (0.65, 1.81, 0.81, 0.84)]}


def gryciuk(t, A, B, C, D):
    """Eq. 1 of Pietras et al. 2022: the convolution integrated from 0 to t, in closed form."""
    Z = (2 * B + C * C * D) / (2 * C)
    return 0.5 * np.sqrt(np.pi) * A * C * np.exp(D * (B - t) + C * C * D * D / 4) * (erf(Z) - erf(Z - t / C))


def get(name):
    if name not in PIETRAS:
        raise SystemExit('FLARESTACK_TEMPLATE=%s is not known; known: %s' % (name, ', '.join(PIETRAS)))
    t = np.linspace(0, 150, 1_500_001)
    f = sum(gryciuk(t, *c) for c in PIETRAS[name])
    i = int(np.argmax(f))
    above = np.flatnonzero(f >= f[i] / 2)
    fwhm = t[above[-1]] - t[above[0]]
    k = float(np.trapezoid(f, t) / (f[i] * fwhm))
    xs, vals = (t[i:] - t[i]) / fwhm, f[i:] / f[i]
    return (lambda x: np.interp(x, xs, vals, right=0.0)), k
