#!/usr/bin/env python3
"""flare_hour.py: how bright a flagged star is in the hour of the flare itself. Written 23 November 2026.

    python extra/flare_hour.py out_v3 --id 176980970
    python extra/flare_hour.py out_kepler --id 6219880

The search blanks the flare, so the charts of a flagged star had a gap where the flare is. This prints the
numbers that fill the gap: the same flares, groups and baseline as hours_before.py, but in the blanked bins the
flare's own light is kept (the plain average of the points in each bin, not the median the search uses, so that
a short spike counts in full). Everything outside the blanked bins is the search's own number and is printed
as a check against hours_before.py.

Per group it prints, in ppm: the bin that holds the peak, the hour after it (bins 1 to 6 after the peak for
10-minute bins), and every blanked bin on its own with the scatter between flares divided by the root of their
number.
"""
import argparse, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import flarestack as fs, afterglow as ag, vet as V


def stack_keep(Y, Yk, pk, sb, eb, W, order):
    """fs.stack once more, returning also the flare's own light in the bins that fs.stack blanks."""
    bw = fs.BW_H
    k = np.rint(fs.lags(W) / bw).astype(int)
    idx = pk[:, None] + k[None, :]
    inr, ci = (idx >= 0) & (idx < len(Y)), np.clip(idx, 0, len(Y) - 1)
    y, yk = np.where(inr, Y[ci], np.nan), np.where(inr, Yk[ci], np.nan)
    blank = (idx >= sb[:, None] - 1) & (idx <= eb[:, None])
    y[blank] = np.nan
    pre_c = idx <= sb[:, None] - 1 - int(round(W['gap'] / bw))
    late = k * bw > W['wmax']
    w = (np.isfinite(y) & (pre_c | np.broadcast_to(late, idx.shape))).astype(float)
    X = np.stack([(k * bw / W['post']) ** p for p in range(order + 1)], axis=1)
    A = np.einsum('bp,eb,bq->epq', X, w, X) + 1e-9 * np.eye(order + 1)
    beta = np.linalg.solve(A, np.einsum('bp,eb,eb->ep', X, w, np.nan_to_num(y))[..., None])[..., 0]
    base = beta @ X.T
    return y - base, np.where(blank, yk - base, np.nan), blank


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('out_dir'); ap.add_argument('--id', required=True); ap.add_argument('--cache', default='data')
    a = ap.parse_args()
    mission, w, H, step_ppm, said, score = V.flagged(a.out_dir, a.id, None)
    meta = json.load(open(os.path.join(a.out_dir, '%s_%d.json' % (mission, int(a.id)))))
    t, f, nfiles, mb, rate = V.download_all(mission, a.id, a.cache, False, 'long' if meta.get('cadence_s', 0) > 300 else 'short', ffi=bool(meta.get('files_ffi')))
    listed = meta.get('flares_from') == 'published list'
    S, W, rng = fs.prepare(t, f, mission, pmax_phase=6.0 if listed else 2.5, known=fs.kepler_flares(a.id) if listed else None, rate=rate), fs.WINDOWS[w], np.random.default_rng(5)
    fs.set_bin(S['dt'])
    fl = S['fl']
    rank = np.argsort(-fl[:, 4])
    nbig = max(1, int(round(dict(fs.CLASSES + [('all', 1.0)])[meta['cls']] * len(fl))))
    big, rest = rank[:nbig], rank[nbig:]
    groups = [('biggest', big), ('middle', rest[:len(rest) // 2]), ('smallest', rest[len(rest) // 2:])]
    ends = 24 * (fl[big, 2] - fl[big, 1]); a0 = float(np.median(ends)) + ag.SETTLE
    res, sd, Rn = V.measure(S, f, W, H, a0, big, groups, rng)

    # the same record with the flares left in, each bin a plain average
    Y, grid = fs.binned(S, f)
    S2 = dict(S); S2['good'] = S['good'].copy()
    for b0, pk0, e0 in fl[:, :3]:
        S2['good'][(t >= b0 - 2 * S['dt']) & (t <= e0 + 12 / 1440)] = True
    fs.OPTS['bin'] = 'mean'; Yk, _ = fs.binned(S2, f); fs.OPTS['bin'] = 'median'
    order, lag = fs.OPTS['order_' + S['mode']], fs.lags(W)
    pk, sb, eb = fs.to_bins(grid, fl[:, 1]), fs.to_bins(grid, fl[:, 0]), fs.to_bins(grid, fl[:, 2] + 10 / 1440)
    bw, k0 = fs.BW_H, int(np.argmin(np.abs(lag)))
    print('%s %s: window %s, %d files, %.0f MB, %d flares, bins of %.1f minutes; values in ppm' % (mission, a.id, w, nfiles, mb, len(fl), 60 * bw))
    out = {'bin_min': round(60 * bw, 2)}
    hrs = [h for h in range(-int(W['pre']), int(W['wmax']))]
    for r in res:
        n = len(r['d'])
        if not n:
            continue
        i = r['idx'].astype(int)
        R, F, blank = stack_keep(Y, Yk, pk[i], sb[i], eb[i], W, order)
        C = np.where(blank, F, R)
        m = lambda M, sel: 1e6 * np.nanmean(M[:, sel], axis=1)                      # one number per flare
        se = lambda v: float(np.nanstd(v, ddof=1) / np.sqrt(np.isfinite(v).sum())) if np.isfinite(v).sum() > 1 else float('nan')
        std = [float(np.nanmean(m(R, (lag > h) & (lag <= h + 1)))) for h in hrs]      # as hours_before.py, flare blanked
        peak = 1e6 * C[:, k0]
        after = (lag > 0) & (lag <= 1 + 1e-9)
        hour = m(C, after)
        print('%-9s %2d flares; peak height %.2f to %.2f %%, median %.2f %%; equivalent duration %.0f to %.0f s, mean %.0f s' % (r['name'], n, 100 * r['amp'].min(), 100 * r['amp'].max(), 100 * np.median(r['amp']), r['ed'].min(), r['ed'].max(), r['ed'].mean()))
        print('   search hours  ' + ' '.join('%+6.0f' % x if np.isfinite(x) else '   nan' for x in std))
        print('   peak bin      %+8.0f +- %.0f (%d flares)' % (np.nanmean(peak), se(peak), np.isfinite(peak).sum()))
        print('   hour after it %+8.0f +- %.0f (%d flares), flare kept' % (np.nanmean(hour), se(hour), np.isfinite(hour).sum()))
        cols = [j for j in range(len(lag)) if blank[:, j].any() and abs(lag[j]) <= 4]
        print('   blanked bins, flare kept: lag in hours, mean, +-, flares blanked there')
        rows = []
        for j in cols:
            v = 1e6 * C[:, j]
            rows.append([round(float(lag[j]), 3), round(float(np.nanmean(v))), round(se(v)), int(blank[:, j].sum())])
            print('      %+6.2f %+8.0f %6.0f %3d' % tuple(rows[-1]))
        half = []
        if bw < 0.3:
            for a1 in (0.0, 0.5):
                v = m(C, (lag > a1) & (lag <= a1 + 0.5 + 1e-9))
                half.append([a1 + 0.25, round(float(np.nanmean(v))), round(se(v))])
            print('   half hours, flare kept: ' + '  '.join('%.2f h: %+d +- %d' % tuple(x) for x in half))
        out[r['name']] = {'n': n, 'peak_ppm': round(float(np.nanmean(peak))), 'peak_se': round(se(peak)), 'hour_ppm': round(float(np.nanmean(hour))), 'hour_se': round(se(hour)),
                          'amp_pct': [round(100 * float(x), 2) for x in (r['amp'].min(), np.median(r['amp']), r['amp'].max())], 'ed_mean_s': round(float(r['ed'].mean()), 1), 'bins': rows, 'half': half, 'search_hours': [None if not np.isfinite(x) else round(x) for x in std]}
    print(json.dumps(out))


if __name__ == '__main__':
    main()
