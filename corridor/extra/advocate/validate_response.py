#!/usr/bin/env python3
"""How far can the response calculation be trusted? (point 2.5 of the debate, 30 November 2026)

response.py predicts the tool's score for a lane without reading a light curve. Here the prediction is compared with
the tool's own full analysis (corridor.analyse with its --inject path) on made-up light curves: white noise of 300 ppm
per point, gaps like Kepler's, a pretend planet, and a lane planted at every transit. The largest ratio of predicted
to measured score, for scores near the thresholds, is the margin that response.py must leave (MARGIN there).

    ../flarestack/.venv/bin/python extra/advocate/validate_response.py        # about two minutes
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import corridor as C
import response as R

CASES = [(5.2, 2.0), (12.0, 3.0), (40.0, 5.0), (150.0, 8.0)]          # period in days, transit length in hours
XS = (0.15, 0.3, 0.5)
HEIGHTS = (30, 60, 100, 200, 300, 600, 1000, 3000)                     # top height of the planted lane, ppm


def light_curve(span=1400.0, sigma=300e-6, seed=1):
    rng = np.random.default_rng(seed)
    t = np.arange(0, span, 0.0204)
    keep = np.ones(len(t), bool)
    for g in np.arange(30, span, 30.5):                                # a one-day gap every month
        keep &= ~((t > g) & (t < g + 1.0))
    t = t[keep]
    return t, 1 + sigma * rng.standard_normal(len(t)), (100 * np.floor(t / 91.5)).astype(int)


if __name__ == '__main__':
    worst = []
    for seed in (1, 2):
        t, y, seg = light_curve(seed=seed)
        for P, Th in CASES:
            koi = dict(kepoi_name='K99999.01', koi_period=str(P), koi_time0bk=str(3.3), koi_duration=str(Th), koi_depth='300')
            base = C.analyse(t, y, seg, [koi], koi)
            pl = dict(koi='K99999.01', per_f={p['f']: p for p in base['per_f']})
            hw = base['mask_half_h'] / 24
            for x in XS:
                r0, c = R.response(P, Th / 24, hw, x, 0.0, exact=False)       # the tool plants its own trial shape: central, straight ramps
                line = '  seed %d, P=%5.1f d, T=%3.1f h, lane at %.2f: ' % (seed, P, Th, x)
                for H in HEIGHTS:
                    zt = C.analyse(t, y, seg, [koi], koi, inject=(H, x)).get('z')
                    zm = R.found(pl, r0, c, float(H), 11)
                    if zt is None or not np.isfinite(zt):
                        continue
                    line += '%d ppm: %.1f/%.1f  ' % (H, zm, zt)
                    if 4.0 <= zt <= 12.0:
                        worst.append((zm / zt, seed, P, Th, x, H, zm, zt))
                print(line + '(predicted/measured)')
    worst.sort(reverse=True)
    print('\nscores measured between 4 and 12 (the range of the thresholds): %d comparisons' % len(worst))
    r = np.array([w[0] for w in worst])
    print('predicted over measured: median %.2f, 90%% point %.2f, largest %.2f, smallest %.2f' % (np.median(r), np.percentile(r, 90), r.max(), r.min()))
    for w in worst[:5]:
        print('   %.2f at seed %d, P=%g d, T=%g h, lane at %.2f, %d ppm: predicted %.1f, measured %.1f' % w)
