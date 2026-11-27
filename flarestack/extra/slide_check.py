#!/usr/bin/env python3
"""Second-look aid: is the light sliding away during the second half of a fitted step?

    python extra/slide_check.py out_v3            # every star above the threshold, then fake level steps on every 8th testable star

Taken straight from the averaged curve, with no fade model: the decline across the second half of the step
window as a share of the step's height, and how sure that decline is. A level step gives about 0; a steady
fade gives about 1.

This is NOT one of the search's checks, on purpose. Tried as a rule ("more than half the step, at 2 sigma"),
it turns away about half of the fake level steps at the smallest size the search finds: under a small real
step the star's own afterglow is still fading. It is useful for steps that are large next to the afterglow,
as a number to read beside the picture.
"""
import csv, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import flarestack as fs, afterglow as ag
out = sys.argv[1]

def slide(s, y, H, tau):
    mid = 0.5 * (s.t0 + H)
    k = (s.t > mid) & (s.t <= H)
    w = s.Wt[:, k].sum(0); ok = w > 0
    if ok.sum() < 3 or tau <= 0:
        return np.nan, np.nan
    p = (s.Wt[:, k] * y[:, k]).sum(0)[ok] / w[ok]; x = s.t[k][ok]; w = w[ok]
    S, Sx, Sxx, Sy, Sxy = w.sum(), (w * x).sum(), (w * x * x).sum(), (w * p).sum(), (w * x * p).sum()
    den = S * Sxx - Sx * Sx
    b = (S * Sxy - Sx * Sy) / den
    r = p - (Sy - b * Sx) / S - b * x                        # scatter about the line, to be honest about correlated noise
    sb = np.sqrt(max(S / den, (w * r * r).sum() / max(1, len(x) - 2) * S / den))
    return -b * (H - mid) / tau, -b / sb

def star(i, w):
    z, meta, rec = ag.load(os.path.join(out, 'tess_%s.npz' % i))
    s = ag.Star(z, w, rec.get(w, 1.0), ag.star_rng(meta))
    s.b_obs, s.yy = s.rhs(s.y), s.sumsq(s.y)
    return s

t = list(csv.DictReader(open(os.path.join(out, 'stage2.csv'))))
f = lambda r, k: float(r[k]) if r.get(k) else -9.0
thr = max(5.0, max(max(f(r, 'zc_short'), f(r, 'zc_long')) for r in t) + 0.5)
print('stars above the threshold (%.2f): decline across the second half of the step as a share of the step, and how sure' % thr)
for r in sorted(t, key=lambda r: -max(f(r, 'z_short'), f(r, 'z_long'))):
    for w in ('short', 'long'):
        if f(r, 'z_' + w) >= thr:
            s = star(r['id'], w)
            so, H, tau, det = s.fit(s.b_obs, s.yy)
            sh, sig = slide(s, s.y, H, tau)
            print('   TIC %-10s %-5s %5.2f %-24s step to %4.1f h: decline %5.2f of the step, %4.1f sigma%s' % (r['id'], w, f(r, 'z_' + w), r['verdict_' + w], H, sh, sig, '   <- slides' if sh > 0.5 and sig > 2 else ''))
print('\nfake level steps at the smallest size the search finds, on every 8th testable star:')
rng = np.random.default_rng(1)
for w, hold in (('short', 3.0), ('long', 6.0)):
    col = 'found_%gh_ppm' % hold
    rows = [r for r in t if r.get(col) and r['n_' + w] and float(r['n_' + w]) >= 12][::8]
    sh, sg, rej = [], [], 0
    for r in rows:
        s = star(r['id'], w)
        c = 1e-6 * float(r[col]) * s.rec
        step = np.broadcast_to(((s.t > 0) & (s.t < hold)).astype(float), s.y.shape)
        y2 = s.y + c * step
        so, H, tau, det = s.fit(s.rhs(y2), s.sumsq(y2))
        a, b = slide(s, y2, H, tau)
        sh.append(a); sg.append(b); rej += (a > 0.5 and b > 2)
    sh, sg = np.array(sh), np.array(sg)
    print('   %-5s window, %g-hour fake steps on %d stars: decline as a share of the step: median %.2f, 90%% below %.2f; would be turned away by "more than half the step, at 2 sigma": %d (%.0f%%); at 2.5 sigma: %d; at 3 sigma: %d' % (
        w, hold, len(rows), np.nanmedian(sh), np.nanpercentile(sh, 90), rej, 100 * rej / len(rows), ((sh > 0.5) & (sg > 2.5)).sum(), ((sh > 0.5) & (sg > 3)).sum()))
