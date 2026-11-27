#!/usr/bin/env python3
"""hours_before.py: a flagged star hour by hour, before the flare as well as after it. Written 20 November 2026.

    python extra/hours_before.py out_v3 --id 176980970
    python extra/hours_before.py out_kepler --id 6219880

The same recipe as vet.py (same flares, same groups by size, same baseline), but the table starts 8 hours before
the peak. The hours before a flare are part of what the baseline is fitted to, so they should lie near zero; how
near shows how well the baseline holds. The hour of the flare itself is left out.
"""
import argparse, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import flarestack as fs, afterglow as ag, vet as V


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
    lag = fs.lags(W)
    hrs = [h for h in range(-int(W['pre']), int(W['wmax'])) if h != 0]
    each = lambda R: [np.nanmean(R[:, (lag > h) & (lag <= h + 1)], axis=1) for h in hrs]
    ns = [float(np.nanstd(v)) for v in each(Rn)]
    print('%s %s: window %s, %d files, %.0f MB, %d flares; hours from %d to %d after the peak (the hour of the flare left out); values in ppm' % (mission, a.id, w, nfiles, mb, len(fl), hrs[0], hrs[-1] + 1))
    print('hours        ' + ' '.join('%6d' % h for h in hrs))
    out = {'hours': hrs}
    for r in res:
        if not len(r['d']):
            continue
        v = [float(1e6 * np.nanmean(x)) if np.isfinite(x).any() else float('nan') for x in each(r['R'])]
        n = [int(np.isfinite(x).sum()) for x in each(r['R'])]
        print('%-9s %2d ' % (r['name'], len(r['d'])) + ' '.join('%+6.0f' % x for x in v))
        print('   flares    ' + ' '.join('%6d' % x for x in n))
        print('   noise     ' + ' '.join('%6.0f' % (1e6 * q / np.sqrt(len(r['d']))) for q in ns))
        out[r['name']] = {'n': len(r['d']), 'ppm': [None if not np.isfinite(x) else round(x) for x in v], 'flares': n}
    print(json.dumps(out))


if __name__ == '__main__':
    main()
