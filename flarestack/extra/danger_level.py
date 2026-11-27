#!/usr/bin/env python3
"""Would a star's small flares be harmless to a swarm and its big ones dangerous? Rough numbers for four hazards.

    python extra/danger_level.py out_v2 --id 176980970

Everything here is order-of-magnitude. The inputs and where they come from:

  star           luminosity, TESS magnitude and distance from the TESS Input Catalog (Stassun+ 2019, arXiv:1905.10694)
  flare light    a 10,000 K glow, of which 18% falls in the TESS band (our own integration of the Planck curve)
  panel          flat, absorbs on one side, radiates from both, 27 C: starlight of 919 W/m2 (0.675 of Earth's)
  worst solar    28 Oct 2003 flare, more than 4.6e32 erg in total light (preliminary, LASP poster, AAS 204, 2004)
  storm scaling  fast-proton dose taken in proportion to flare energy and to 1/distance^2
                 (Takahashi+ 2016, arXiv:1611.06015: theory E^(5/6), solar data about E^1.2)
  gas cloud      as much energy of motion as the flare has light (about true for the Sun), 1000 km/s,
                 spread over a cone of pi steradians, passing in one hour. Other stars' clouds seem to carry
                 about 100 times less energy of motion than this rule says (Moschou+ 2019, arXiv:1904.09598),
                 so both versions are printed.
  UV             48% of a 10,000 K glow is bluer than 400 nm (our integration); the Sun gives an Earth satellite
                 about 115 W/m2 bluer than 400 nm (round figure, not looked up)
  TESS zero      a star of TESS magnitude 0 gives 4.03e-6 erg/s/cm2 in the band (Sullivan+ 2015; quoted from memory)
"""
import argparse, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import flarestack as fs
import vet

LSUN = 3.828e33                                   # erg/s
FLARE_IN_BAND, FLARE_UV = 0.18, 0.48
PANEL_W = 919.0                                   # W/m2 that keeps the flat panel at 300 K
E_SUN_WORST = 4.6e32                              # erg
C_OVER_V, CONE, PASS_S = 300.0, 4.0, 3600.0       # c / cloud speed; 4 pi / cone solid angle; passage time in s
SUN_UV_YEAR = 115.0 * 3.156e7                     # J/m2 per year


def tic_row(tic):
    txt = fs.http_get(fs.VIZIER + '?-source=IV/39/tic82&TIC=%d&-out=Tmag,Lum,Dist&-out.max=5' % int(tic), timeout=120).decode('utf-8', 'replace')
    rows = [l for l in txt.splitlines() if l and not l.startswith('#')]
    names, vals = rows[0].split('\t'), rows[3].split('\t')
    return {k: float(v) for k, v in zip(names, vals)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out_dir'); ap.add_argument('--id', required=True)
    ap.add_argument('--cache', default='data'); ap.add_argument('--keep', action='store_true')
    a = ap.parse_args()
    meta = json.load(open(os.path.join(a.out_dir, 'tess_%d.json' % int(a.id))))
    star = tic_row(a.id)
    t, f, nfiles, mb = vet.download('tess', a.id, a.cache, a.keep)
    S = fs.prepare(t, f, 'tess')
    fl = S['fl']
    years = sum(t[b - 1] - t[a_] for a_, b in S['cks']) / 365.25
    L = star['Lum'] * LSUN
    mbol = 4.74 - 2.5 * np.log10(star['Lum']) + 5 * np.log10(star['Dist'] / 10)
    in_band = (4.03e-6 * 10 ** (-0.4 * star['Tmag'])) / (2.518e-5 * 10 ** (-0.4 * mbol))      # share of the star's light in the TESS band
    k = in_band / FLARE_IN_BAND                         # flare energy = k * ED * L, flare peak = k * height * L
    d_au = np.sqrt(star['Lum'] / (PANEL_W / 1361.0))    # distance where the panel sits at 27 C
    rank = np.argsort(-fl[:, 4])
    nbig = max(1, int(round(dict(fs.CLASSES)[meta['cls']] * len(fl))))
    ED, amp = fl[:, 4], fl[:, 3]
    E = k * ED * L
    warm = 300 * ((1 + k * amp) ** 0.25 - 1)            # degrees a 27 C panel warms at the flare's peak
    storm = E / E_SUN_WORST / d_au ** 2                 # fast-proton dose in units of the worst solar storm as felt at Earth
    push = 2 * k * ED * C_OVER_V * CONE / PASS_S        # gas cloud's push over the starlight's push, Sun's rule
    print('TIC %s: %.4f of the Sun\'s output, %.0f%% of it in the TESS band, so flare energy = %.2f x ED x star output' % (a.id, star['Lum'], 100 * in_band, k))
    print('room-temperature distance %.3f AU; %d flares in %.2f years of data; the search class starts at ED %.0f s' % (d_au, len(fl), years, ED[rank[:nbig]].min()))
    print('%-9s %8s %22s %24s %30s %34s %30s' % ('flares', 'per year', 'energy / worst solar', 'flash warms panel (C)', 'proton storm (worst = 1)', 'cloud push / light push, Sun rule', 'same, clouds 100x weaker'))
    for name, g in (('smaller', rank[nbig:]), ('big', rank[:nbig])):
        print('%-9s %8.0f %12.1f (max %5.1f) %14.1f (max %4.1f) %14.0f (%4.0f-%-6.0f) %18.1f (%5.1f-%-6.0f) %16.2f (%.2f-%.1f)' % (
            name, len(g) / years, np.median(E[g]) / E_SUN_WORST, E[g].max() / E_SUN_WORST, np.median(warm[g]), warm[g].max(),
            np.median(storm[g]), storm[g].min(), storm[g].max(), np.median(push[g]), push[g].min(), push[g].max(),
            np.median(push[g]) / 100, push[g].min() / 100, push[g].max() / 100))
    small = rank[nbig:]
    print('proton storms of a year: %.0f worst-solar-storm units, %.0f%% of it from the smaller flares; with hardware 1000 times tougher, %.0f units a year' % (
        storm.sum() / years, 100 * storm[small].sum() / storm.sum(), storm.sum() / years / 1000))
    uv = (k * ED).sum() / years * PANEL_W * FLARE_UV
    print('flare light of a year = %.0f s of normal starlight; its UV is 1/%.0f of what an Earth satellite gets from the Sun in a year' % ((k * ED).sum() / years, SUN_UV_YEAR / uv))
    level = 100 * PASS_S / (2 * k * C_OVER_V * CONE)
    print('the cloud pushes as hard as the starlight from ED %.1f s (Sun rule) or %.0f s (clouds 100x weaker); above the second: %d of %d flares, %d of the %d big ones' % (
        level / 100, level, int((ED >= level).sum()), len(ED), int((ED[rank[:nbig]] >= level).sum()), nbig))


if __name__ == '__main__':
    main()
