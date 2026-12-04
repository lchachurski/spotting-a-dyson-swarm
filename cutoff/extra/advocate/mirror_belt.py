#!/usr/bin/env python3
"""mirror_belt.py: collectors that reflect the unused light as MIRRORS (not as matt surfaces): what step does a distant
observer see? (test 09 of idea 3, round 2, point 2.1 of the advocate)

    cd cutoff && ../flarestack/.venv/bin/python -B extra/advocate/mirror_belt.py

reflected_light.py treated matt reflectors and one reflection, by integration. This script follows single photons, so it can
treat flat mirrors that are a little off, and any number of reflections. Setting: the collectors sit on a shell far from the
star, in a belt between latitudes -h and +h (h = 90: all around), and cover a share tau of every line of sight there.
Blueward of the cutoff a collector absorbs. Redward it reflects from the side that faces the star:
  matt     light leaves by Lambert's law around the direction to the star;
  mirror   a flat mirror whose normal is off the direction to the star by an angle e (any azimuth). The star's image goes
           2e aside. If the reflected ray passes within the star's radius of its centre the light is back on the star (lost).
A photon that is reflected crosses the inside of the shell and meets the shell again on the other side; there it is reflected
again with probability tau if it is inside the belt, and so on, until it leaves. Photons are counted by the latitude of the
direction in which they leave. Per steradian, in units of the star's own light: blue(b) and red(b); step = 1 - blue/red.
"One reflection" drops the photons that would be reflected a second time.

Checks printed: a shell must give red = 1 at every latitude for both surfaces (nothing is lost); the matt belt with one
reflection must agree with reflected_light.py (3.7% in the plane under a dimming of 15%, when the second pass through the
belt is left out as it is there); the number of photons that leave must equal the number sent minus those absorbed.
Pure geometry, no data.
"""
import numpy as np

RNG = np.random.default_rng(5)
ALPHA = np.degrees(1 / 215.0)                 # the star's apparent radius from the collector, degrees (the Sun from 1 au: 0.27)


def unit(n):
    v = RNG.normal(size=(n, 3)); return v / np.linalg.norm(v, axis=1)[:, None]


def frame(v):
    """Two unit vectors at right angles to v and to each other."""
    a = np.where(np.abs(v[:, [2]]) < 0.9, np.array([[0.0, 0.0, 1.0]]), np.array([[1.0, 0.0, 0.0]]))
    e1 = np.cross(v, a); e1 /= np.linalg.norm(e1, axis=1)[:, None]
    return e1, np.cross(v, e1)


def tilt(v, ang_deg):
    """v turned by ang (degrees, one per row) toward a random azimuth."""
    e1, e2 = frame(v); a = np.radians(ang_deg)[:, None]; psi = RNG.uniform(0, 2 * np.pi, len(v))[:, None]
    return np.cos(a) * v + np.sin(a) * (np.cos(psi) * e1 + np.sin(psi) * e2)


def lambert(n_hat):
    """Directions by Lambert's law around n_hat."""
    e1, e2 = frame(n_hat); u = RNG.uniform(size=len(n_hat)); psi = RNG.uniform(0, 2 * np.pi, len(n_hat))
    ct = np.sqrt(u)[:, None]; st = np.sqrt(1 - u)[:, None]
    return ct * n_hat + st * (np.cos(psi)[:, None] * e1 + np.sin(psi)[:, None] * e2)


def run(h, tau, surface, e_lo=0.0, e_hi=0.0, n=3_000_000, one=False, second_pass=True):
    """Returns the latitudes (degrees) of the red photons that leave, the number lost on the star, and n."""
    sh = np.sin(np.radians(h))
    r = unit(n); u = r.copy()                                # position on the shell, direction of travel
    out = []; lost = 0; alive = np.ones(n, bool); first = True
    for bounce in range(60):
        idx = np.where(alive)[0]
        if len(idx) == 0:
            break
        rr, uu = r[idx], u[idx]
        hit = (np.abs(rr[:, 2]) <= sh) & (RNG.uniform(size=len(idx)) < tau)
        if not first and one:                                # one reflection only: a second meeting ends the photon
            if second_pass:
                hit_again = hit
                out.append(uu[~hit_again]); alive[idx] = False
                break
            out.append(uu); alive[idx] = False
            break
        out.append(uu[~hit]); alive[idx[~hit]] = False
        j = idx[hit]; rr, uu = rr[hit], uu[hit]
        if surface == 'matt':
            un = lambert(-rr)
        else:
            nh = tilt(-rr, RNG.uniform(e_lo, e_hi, len(j)))    # the mirror's normal
            un = uu - 2 * np.sum(uu * nh, axis=1)[:, None] * nh
        inward = np.sum(rr * un, axis=1)                       # negative: the photon goes back inside the shell
        gone = inward >= 0                                     # reflected outward (does not happen for small errors): it leaves
        if gone.any():
            out.append(un[gone]); alive[j[gone]] = False
        miss = np.sqrt(np.clip(1 - inward ** 2, 0, 1))         # sine of the angle between the ray and the direction to the star
        onstar = (~gone) & (miss < np.sin(np.radians(ALPHA)))
        lost += int(onstar.sum()); alive[j[onstar]] = False
        keep = ~gone & ~onstar
        r2 = rr[keep] - 2 * inward[keep][:, None] * un[keep]  # where the chord meets the shell again
        r[j[keep]] = r2 / np.linalg.norm(r2, axis=1)[:, None]; u[j[keep]] = un[keep]
        first = False
    o = np.concatenate(out)
    return np.degrees(np.arcsin(np.clip(o[:, 2], -1, 1))), lost, n


BINS = ((0, 3), (3, 7), (8, 12), (13, 17), (18, 25), (30, 45), (45, 60), (60, 90))


def table(h, tau, surface, **kw):
    lat, lost, n = run(h, tau, surface, **kw)
    cells = []
    for lo, hi in BINS:
        share = np.sin(np.radians(hi)) - np.sin(np.radians(lo))              # of all directions, both hemispheres together
        red = np.mean((np.abs(lat) >= lo) & (np.abs(lat) < hi)) * len(lat) / n / share
        mid = 0.5 * (lo + hi); blue = 1 - (tau if mid <= h else 0.0)
        cells.append((red, blue, 100 * (1 - blue / red)))
    return cells, lost / n


def show(tag, h, tau, surface, **kw):
    cells, lost = table(h, tau, surface, **kw)
    print('   %-58s %s | back on the star %.1f%%' % (tag, '  '.join('%5.3f %4.1f%%' % (c[0], c[2]) for c in cells), 100 * lost))


TAU = 0.15
print('Share of every line of sight covered inside the belt: %.0f%%. Per column: red light toward that latitude (1 = undimmed), and the step' % (100 * TAU))
print('   %-58s %s' % ('observer at latitude (degrees)', '  '.join('%5s-%-5s' % b for b in BINS)))
print('ALL AROUND THE STAR (check: red must be 1)')
show('matt, all reflections', 90, TAU, 'matt')
show('mirrors off by 0.3 to 2.5 deg, all reflections', 90, TAU, 'mirror', e_lo=0.3, e_hi=2.5)
print('BELT WITHIN 10 DEGREES OF ITS PLANE')
show('matt, one reflection, no second pass (as reflected_light)', 10, TAU, 'matt', one=True, second_pass=False)
show('matt, all reflections', 10, TAU, 'matt')
show('mirrors off by 0 to 0.1 deg (facing the star squarely)', 10, TAU, 'mirror', e_lo=0.0, e_hi=0.1)
show('mirrors off by 0.3 to 2.5 deg, one reflection', 10, TAU, 'mirror', e_lo=0.3, e_hi=2.5, one=True)
show('mirrors off by 0.3 to 2.5 deg, all reflections', 10, TAU, 'mirror', e_lo=0.3, e_hi=2.5)
show('mirrors off by 2.5 to 5 deg, all reflections', 10, TAU, 'mirror', e_lo=2.5, e_hi=5.0)
show('mirrors off by 5 to 10 deg, all reflections', 10, TAU, 'mirror', e_lo=5.0, e_hi=10.0)
show('mirrors off by 10 to 20 deg, all reflections', 10, TAU, 'mirror', e_lo=10.0, e_hi=20.0)
print('BELT WITHIN 30 DEGREES OF ITS PLANE')
show('matt, all reflections', 30, TAU, 'matt')
show('mirrors off by 0.3 to 2.5 deg, all reflections', 30, TAU, 'mirror', e_lo=0.3, e_hi=2.5)
show('mirrors off by 5 to 10 deg, all reflections', 30, TAU, 'mirror', e_lo=5.0, e_hi=10.0)
print('BELT WITHIN 2 DEGREES OF ITS PLANE (thin)')
show('matt, all reflections', 2, TAU, 'matt')
show('mirrors off by 0.3 to 0.6 deg, all reflections', 2, TAU, 'mirror', e_lo=0.3, e_hi=0.6)
show('mirrors off by 0.3 to 2.5 deg, all reflections', 2, TAU, 'mirror', e_lo=0.3, e_hi=2.5)
print('   (the star is %.2f degrees in radius from the collector; a mirror off by less than half of that sends its light back onto the star)' % ALPHA)
