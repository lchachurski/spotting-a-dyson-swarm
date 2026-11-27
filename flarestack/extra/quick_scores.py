#!/usr/bin/env python3
"""Score the stars that are not yet in a results folder's search table, without the slow fake-step part.

    python extra/quick_scores.py out_v2

For a first look while a batch is still running, or when there is no time for the full search.
"""
import csv, glob, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import afterglow as ag


def checks(r, w, t):
    v = ag.verdict(r['z_' + w], r['end_%s_h' % w], r['level_' + w] if r['level_' + w] is not None else np.nan, r['rot_h'], t)
    if v == 'ok':
        v = ('too few flares' if 'same_every_time_' + w not in r else 'not the same every time' if r['same_every_time_' + w] != 'yes'
             else 'not repeatable' if r['repeatable_' + w] != 'yes' else 'passes every check')
    return v


if __name__ == '__main__':
    out, t0 = sys.argv[1], time.time()
    old = {r['id']: r for r in csv.DictReader(open(os.path.join(out, 'stage2.csv')))} if os.path.exists(os.path.join(out, 'stage2.csv')) else {}
    paths = [p for p in sorted(glob.glob(os.path.join(out, '*.npz'))) if os.path.basename(p).split('_', 1)[1][:-4] not in old and os.path.exists(p[:-4] + '.json')]
    with ProcessPoolExecutor(8) as ex:
        rows = [r for r in ex.map(ag._score, paths, chunksize=8) if r is not None]
    zc_old = max([float(r[k]) for r in old.values() for k in ('zc_short', 'zc_long') if r[k]] or [-9])
    zc = [r[k] for r in rows for k in ('zc_short', 'zc_long') if k in r]
    thr = max(5.0, max(zc_old, max(zc)) + 0.5)
    above = [(r['id'], w, r['z_' + w], checks(r, w, thr)) for r in rows for w in ('short', 'long') if 'z_' + w in r and r['z_' + w] >= thr]
    near = [(r['id'], w, r['z_' + w]) for r in rows for w in ('short', 'long') if 'z_' + w in r and 5.0 <= r['z_' + w] < thr and checks(r, w, 5.0) == 'passes every check']
    n12 = sum(1 for r in rows if r.get('n_short', 0) >= 12)
    print('%d stars not yet in the search table were scored in %.0f s; %d of them have 12 usable big flares' % (len(rows), time.time() - t0, n12))
    print('highest chance-only score among them %.2f, among the earlier stars %.2f: threshold %.2f' % (max(zc), zc_old, thr))
    print('above the threshold:', above)
    print('pass checks 2 to 5 with a score from 5 up to the threshold:', near)
    json.dump(dict(n=len(rows), n12=n12, thr=thr, above=above, near=near), open(os.path.join(out, 'quick_scores.json'), 'w'))
