#!/usr/bin/env python3
"""Extra check for a flagged star: the big flares the search did not use, and all flares sorted by peak height.

    python extra/skipped_flares.py out_v2 --id 176980970

The search averages only big flares that sit alone in a long window with good data on both sides. The big
flares it skipped played no part in flagging the star, so they are a small independent sample.

The measure is taken straight from the detrended brightness, with no baseline fit: the mean from when the
flares have ended until the flagged step's end, minus the mean of the 3 hours after that. A flare counts only
if no other big flare falls between 3 hours before it and the end of those comparison hours.
"""
import argparse, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import flarestack as fs
import afterglow as ag
import vet

AFTER = 3.0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out_dir'); ap.add_argument('--id', required=True)
    ap.add_argument('--window', choices=list(ag.SETS)); ap.add_argument('--cache', default='data'); ap.add_argument('--keep', action='store_true')
    a = ap.parse_args()
    mission, w, H, step_ppm, said, score = vet.flagged(a.out_dir, a.id, a.window)
    meta = json.load(open(os.path.join(a.out_dir, '%s_%d.json' % (mission, int(a.id)))))
    z = np.load(os.path.join(a.out_dir, '%s_%d.npz' % (mission, int(a.id))))
    t, f, nfiles, mb = vet.download(mission, a.id, a.cache, a.keep)
    S = fs.prepare(t, f, mission)
    Y, grid = fs.binned(S, S['f'])
    fl = S['fl']
    rank = np.argsort(-fl[:, 4])
    nbig = max(1, int(round(dict(fs.CLASSES)[meta['cls']] * len(fl))))
    big = np.sort(rank[:nbig])
    isbig = np.zeros(len(fl), bool); isbig[big] = True
    used = np.array([np.any(np.abs(z[w + '_tpeak'] - tp) < 1e-6) for tp in fl[:, 1]])       # the flares the search itself averaged
    pk, eb = fs.to_bins(grid, fl[:, 1]), fs.to_bins(grid, fl[:, 2] + 10 / 1440)
    a0 = float(np.median(24 * (fl[big, 2] - fl[big, 1]))) + ag.SETTLE
    nb = lambda h: int(round(h / fs.BW_H))

    def stat(p, e):
        """brightness from a0 to H hours after the peak (never before the flare's own end) minus the 3 h after H"""
        if p < 0 or e < 0:
            return np.nan
        i0, i1, i2 = max(p + nb(a0), e + 1), p + nb(H), p + nb(H + AFTER)
        if i2 >= len(Y) or i1 - i0 < 3:
            return np.nan
        A, B = Y[i0:i1 + 1], Y[i1 + 1:i2 + 1]
        if np.isfinite(A).mean() < 0.5 or np.isfinite(B).mean() < 0.5:
            return np.nan
        return float(np.nanmean(A) - np.nanmean(B))

    def alone(i):
        o = big[big != i]
        return not np.any((fl[o, 0] > fl[i, 0] - 3 / 24) & (fl[o, 0] < fl[i, 1] + (H + AFTER) / 24))

    d = np.array([stat(pk[i], eb[i]) if alone(i) else np.nan for i in range(len(fl))])
    rng = np.random.default_rng(11)
    dn = np.array([stat(p, p + 4) for p in rng.integers(0, len(Y), 20000)])
    s1 = float(np.nanstd(dn))
    print('%s %s: step to %.1f h. %d flares, the search class is the biggest %d, of which it averaged %d. Noise of one flare %.0f ppm' % (
        mission, a.id, H, len(fl), nbig, int((used & isbig).sum()), 1e6 * s1))

    def line(name, m):
        v = d[m & np.isfinite(d)]
        if len(v) == 0:
            return print('   %-48s none usable' % name)
        own = 1e6 * np.std(v, ddof=1) / np.sqrt(len(v)) if len(v) > 1 else np.nan
        print('   %-48s %2d flares, energy median %5.0f s, height %4.1f%%: %+6.0f ppm, +- %4.0f from the noise, +- %4.0f from their own scatter' % (
            name, len(v), np.median(fl[m & np.isfinite(d), 4]), 100 * np.median(fl[m & np.isfinite(d), 3]), 1e6 * v.mean(), 1e6 * s1 / np.sqrt(len(v)), own))

    line('big flares the search averaged', isbig & used)
    line('big flares the search skipped (never used)', isbig & ~used)
    line('smaller flares', ~isbig)
    ok = np.isfinite(d)
    print('   all usable flares by peak height:')
    for g in np.array_split(np.argsort(fl[ok, 3]), 5 if ok.sum() >= 45 else 4):
        h, v = fl[ok, 3][g], d[ok][g]
        print('      height %4.1f-%-5.1f%%, %2d flares, %2d of them in the search class: %+6.0f +- %4.0f ppm' % (
            100 * h.min(), 100 * h.max(), len(g), int(isbig[ok][g].sum()), 1e6 * v.mean(), 1e6 * s1 / np.sqrt(len(g))))


if __name__ == '__main__':
    main()
