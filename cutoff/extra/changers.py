#!/usr/bin/env python3
"""changers.py: second look at stars that changed between SPHEREx visits in one detector only.

    python extra/changers.py kepler

A star's level in a visit is measured against its own smooth curve. If the calibration of a detector drifts from
visit to visit, every star moves together. So first the middle level of all clean stars is worked out for each
stretch of 20 days and for each detector, and taken off. Then the count of `search3.py judge` is repeated.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search3 as S3


def count(l1, e1, l2, e2, label):
    two = np.isfinite(l1).sum(1) >= 2
    d1, s1, a1, b1 = S3.pairs(l1, e1); d2, s2, a2, b2 = S3.pairs(l2, e2)
    r = np.arange(len(l1))
    d2s = l2[r, b1] - l2[r, a1]; s2s = np.hypot(e2[r, b1], e2[r, a1]); d1s = l1[r, b2] - l1[r, a2]; s1s = np.hypot(e1[r, b2], e1[r, a2])
    big1 = two & (abs(d1) >= 5 * s1) & (abs(d1) >= 4); big2 = two & (abs(d2) >= 5 * s2) & (abs(d2) >= 4)
    blue = big1 & (abs(d2s) + 2 * s2s <= 0.5 * abs(d1)); red = big2 & (abs(d1s) + 2 * s1s <= 0.5 * abs(d2))
    print('%s: detector 1 changed by 4%% or more: %d; detector 2: %d; detector 1 only: %d (%d dimmer later, %d brighter); detector 2 only: %d (%d dimmer, %d brighter)' % (
        label, big1.sum(), big2.sum(), blue.sum(), (d1[blue] < 0).sum(), (d1[blue] > 0).sum(), red.sum(), (d2[red] < 0).sum(), (d2[red] > 0).sum()))
    return blue, d1, s1, d2s, s2s, a1, b1


def main():
    name = sys.argv[1]
    z = np.load(os.path.join(P.out_dir(name), 'search3.npz')); d = {k: z[k] for k in z.files}
    col = d['bp'] - d['rp']
    k = (d['images'] >= 70) & (d['mjy'] >= 6) & (d['mjy'] <= S3.BRIGHT) & np.isfinite(col) & (d['scatter'] <= 4)
    k &= d['f75'] <= np.median(d['f75'][k]) + 3 * S3.rob(d['f75'][k])
    idx = np.where(k)[0]
    L = d['levels'][idx]; l1, e1, l2, e2, t = L[:, 0].copy(), L[:, 1], L[:, 2].copy(), L[:, 3], L[:, 4]
    count(l1, e1, l2, e2, 'as measured')
    print('middle level of all clean stars, by stretch of 20 days (percent; a steady instrument gives zero):')
    ok = np.isfinite(t)
    bins = np.floor(t / 20.0)
    for b in np.unique(bins[ok]):
        m = bins == b
        if m.sum() < 300:
            continue
        m1, m2 = np.nanmedian(l1[m]), np.nanmedian(l2[m])
        print('   around MJD %.0f: detector 1 %+.2f, detector 2 %+.2f  (%d star visits)' % (20 * b + 10, m1, m2, m.sum()))
        l1[m] -= m1; l2[m] -= m2
    blue, d1, s1, d2s, s2s, a1, b1 = count(l1, e1, l2, e2, 'with the middle level taken off')
    print('detector 1 only, after that, the most significant:')
    for o in np.argsort(-np.where(blue, abs(d1) / np.where(s1 > 0, s1, 1), 0))[:min(12, int(blue.sum()))]:
        i = idx[o]
        print('   %-20d RP %5.2f colour %5.2f %6.1f mJy scatter %.1f%%: %+5.1f +- %.1f%% against %+5.1f +- %.1f%%, visits around MJD %.0f and %.0f' % (
            d['source_id'][i], d['rp'][i], col[i], d['mjy'][i], d['scatter'][i], d1[o], s1[o], d2s[o], s2s[o], t[o, a1[o]], t[o, b1[o]]))


if __name__ == '__main__':
    main()
