#!/usr/bin/env python3
"""A lane wider than the planet needs (point 3.3 of the debate, 1 December 2026; widened in round 4).

The paper's lane is the narrowest one that keeps the whole stellar disc in view from the planet: a hole of radius
(1 - x) stellar radii in a swarm at x of the planet's distance. Its flat top lasts while the planet's centre is on the
disc. A wider hole (a safety margin, or a moon's orbit kept lit as well) is wholly in front of the disc for a shorter
time, so its top is shorter than the transit, and higher: f * r^2 for a hole of radius r stellar radii, lasting while
the planet's offset is below (1 - r) / x stellar radii.

Round 4 (1 December, evening): the advocate pointed out that this holds only for a hole smaller than the disc. A lane that
keeps lit a zone of m stellar radii around the planet is a hole of radius r = 1 - x + m x. For m above 1 the hole is
larger than the disc: the top is f (the whole disc is seen through the hole), it lasts while the planet's offset is
below m - 1 stellar radii (longer than the transit for m above 2), and each ramp lasts 1 / x central transits. The
cases with m = 1, 2 and 3 are added, the durations are measured on the computed curve, and the count is also given for
the planets of 2.5 Earth radii or more, where a home would be a moon.

Does the search find such a lane as well as the narrow one? Same response calculation as response.py (the tool's own
fit on a noise-free lane, then the heights and noise measured for each planet), with the hole radius as a parameter,
for the planets that receive 0.2 to 5 times the Earth's light. Nothing is read but the saved tables.

    ../flarestack/.venv/bin/python -B extra/advocate/wider_lane.py        # about 40 seconds on 8 cores
"""
import csv, os, sys
from multiprocessing import Pool
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import response as R

MOON = 384400.0 / 695700.0          # the Moon's distance from the Earth in solar radii (standard values, from memory)
X = (0.2, 0.3)
FR = (1e-3, 1e-2)


def cases(x):
    return (('the narrowest lane', 1 - x), ('10% wider', 1.1 * (1 - x)), ('wide enough to keep a Moon-like orbit lit', (1 - x) + MOON * x),
            ('keeps lit a zone of one stellar radius', 1.0), ('a zone of two stellar radii', 1 + x), ('a zone of three stellar radii', 1 + 2 * x))


def lane_r(t, T, x, b, rho):
    """Extra light of a hole of radius rho stellar radii, top height one: the overlap of the hole with the stellar disc."""
    v = 2.0 * np.sqrt(max(1 - b * b, 1e-6)) / T
    D = x * np.sqrt((v * t) ** 2 + b * b)
    A = np.zeros_like(D)
    A[D <= 1 - rho] = np.pi * rho * rho
    m = (D > 1 - rho) & (D < 1 + rho)
    d = np.maximum(D[m], 1e-12)
    a1 = np.arccos(np.clip((d * d + rho * rho - 1) / (2 * d * rho), -1, 1))
    a2 = np.arccos(np.clip((d * d + 1 - rho * rho) / (2 * d), -1, 1))
    A[m] = rho * rho * a1 + a2 - 0.5 * np.sqrt(np.clip((-d + rho + 1) * (d + rho - 1) * (d - rho + 1) * (d + rho + 1), 0, None))
    A[D <= rho - 1] = np.pi                                              # the whole disc is seen through a hole larger than the disc
    return A / (np.pi * rho * rho)


def one(pl):
    out = dict(koi=pl['koi'])
    seed = int(pl['koi'][1:6]) + 7                                   # the draws that response.py uses for its smallest lane
    for x in X:
        for k, (name, rho) in enumerate(cases(x)):
            R.lane = lambda t, T, xx, b, rho=rho: lane_r(t, T, xx, b, rho)
            r0, c = R.response(pl['period'], pl['T'], pl['hw'], x, pl['b'], exact=True, Tc=pl['Tc'])
            for fr in FR:
                z = R.found(pl, r0, c, 1e6 * fr * rho * rho, seed, R.NEED)
                out['x%g_c%d_f%g' % (x, k, fr)] = int(z >= R.MARGIN * pl['thr'])
    return out


if __name__ == '__main__':
    cat = {r['kepoi_name']: r for r in csv.DictReader(open(os.path.join(HERE, 'data_catalogs', 'koi_cumulative.csv')))}
    pls = [p for p in R.planets() if 0.2 <= R.num(cat[p['koi']]['koi_insol']) <= 5]
    with Pool(8) as pool:
        rows = pool.map(one, pls, chunksize=8)
    rad = {p['koi']: R.num(cat[p['koi']]['koi_prad']) for p in pls}
    big = [r for r in rows if rad[r['koi']] >= 2.5]
    print('%d planets that receive 0.2 to 5 times the Earth\'s light (%d of them of 2.5 Earth radii or more); margin of 30%%, four usable transits' % (len(rows), len(big)))
    t = np.linspace(-20, 20, 400001)
    for x in X:
        print('swarm at %g of the planet\'s distance' % x)
        for k, (name, rho) in enumerate(cases(x)):
            m = (rho - 1 + x) / x                                           # the zone kept lit around the planet, in stellar radii
            y = lane_r(t, 1.0, x, 0.0, rho)                                 # a central transit that lasts one unit of time
            top = np.ptp(t[y >= y.max() * (1 - 1e-9)]); whole = np.ptp(t[y > 0])
            want_top, want_ramp = abs(1 - m), (rho / x if m < 1 else 1 / x)
            assert abs(top - want_top) < 2e-3 and abs((whole - top) / 2 - want_ramp) < 2e-3, (name, top, want_top, whole, want_ramp)
            print('   %-42s zone %.2f, hole %.3f stellar radii; top %4.0f%% of a central transit, each ramp %.2f transits, height %.2f f;  flagged: %s;  of the %d larger planets: %s' % (
                name, m, rho, 100 * top, (whole - top) / 2, min(rho * rho, 1.0), ',  '.join('f=%g%%: %3d' % (100 * fr, sum(r['x%g_c%d_f%g' % (x, k, fr)] for r in rows)) for fr in FR),
                len(big), ', '.join('%d' % sum(r['x%g_c%d_f%g' % (x, k, fr)] for r in big) for fr in FR)))
    print('(the durations are measured on the computed curve and agree with |1 - m| transits for the top and, for each ramp, (1 - x + m x) / x below m = 1 and 1 / x above)')
