#!/usr/bin/env python3
"""Are a star's "flares" real, or crests of a regular swing? The flare finder is run on the light curve as
it is and turned upside down. A real flare star gives many flares and few dips; a swinging star gives both.

    python extra/dips_check.py out_v2 --rate 3 --control 30      # stars finding more than 3 flares a day, plus 30 others
    python extra/dips_check.py out_v2 --ids 176980970,270491761

Downloads the stars' 2-minute files again (streamed and deleted) and writes <out>/dips.csv.
"""
import argparse, csv, os, sys
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import flarestack as fs


def count(ident, cache):
    urls = fs.tess_urls(ident)
    if not urls:
        return None
    paths = list(fs._fetch_pool().map(lambda u: fs.fetch(u[1], cache), urls))
    parts = [fs.read_lc(p, 'tess') for p in paths]
    for p in paths:
        os.remove(p)
    t, f = np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])
    o = np.argsort(t); t, f = t[o], f[o]
    dt = float(np.median(np.diff(t)))
    up = down = 0
    for a, b in fs.chunks(t):
        up += len(fs.detect_flares(t[a:b], f[a:b], dt)[0])
        down += len(fs.detect_flares(t[a:b], 2.0 - f[a:b], dt)[0])
    return up, down, len(paths)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out'); ap.add_argument('--rate', type=float, default=3.0); ap.add_argument('--control', type=int, default=0)
    ap.add_argument('--ids'); ap.add_argument('--cache', default='data'); ap.add_argument('--append', action='store_true')
    ap.add_argument('--list', help='file with star ids, one per line'); ap.add_argument('--workers', type=int, default=8)
    ap.add_argument('--todo', action='store_true', help='with --list or --rest: leave out the stars already in dips.csv')
    ap.add_argument('--rest', action='store_true', help='every star with curves that is not yet in dips.csv')
    a = ap.parse_args()
    os.makedirs(a.cache, exist_ok=True)
    num = lambda v: float(v) if v not in ('', None) else np.nan
    rows = {r['id']: r for r in csv.DictReader(open(os.path.join(a.out, 'summary.csv'))) if r['n_short'] or r['n_long']}
    rate = {k: num(r['n_flares']) / max(num(r['days']), 1) for k, r in rows.items()}
    done = {r['id'] for r in csv.DictReader(open(os.path.join(a.out, 'dips.csv')))} if os.path.exists(os.path.join(a.out, 'dips.csv')) else set()
    if a.ids:
        todo = [(k, 'asked') for k in a.ids.split(',')]
    elif a.list:
        todo = [(l.split()[0], 'listed') for l in open(a.list) if l.strip() and not l.startswith('#') and not (a.todo and l.split()[0] in done)]
    elif a.rest:
        todo = [(k, 'rest') for k in sorted(rows, key=int) if k not in done]
    else:
        sus = sorted((k for k in rows if rate[k] > a.rate), key=lambda k: -rate[k])
        rest = sorted(k for k in rows if rate[k] <= a.rate)
        ctl = list(np.random.default_rng(7).choice(rest, size=min(a.control, len(rest)), replace=False)) if a.control else []
        todo = [(k, 'many flares a day') for k in sus] + [(k, 'control') for k in ctl]
    path = os.path.join(a.out, 'dips.csv')
    fields = ['id', 'group', 'flares', 'dips', 'dips_per_flare', 'flares_per_day', 'rot_period_d', 'files']
    old = list(csv.DictReader(open(path))) if a.append and os.path.exists(path) else []
    ids = {k for k, _ in todo}
    keep = [r for r in old if r['id'] not in ids]
    out = []
    with open(path, 'w', newline='') as fh:                   # rows are written as they come, so a stopped run keeps its work
        w = csv.DictWriter(fh, fields); w.writeheader(); w.writerows(keep); fh.flush()
        with ProcessPoolExecutor(a.workers) as ex:
            jobs = {ex.submit(count, k, a.cache): (k, why) for k, why in todo}
            for n, job in enumerate(as_completed(jobs)):
                k, why = jobs[job]
                try:
                    c = job.result()
                except Exception as e:
                    print('%s failed: %s' % (k, e), flush=True); continue
                if c is None:
                    continue
                up, down, files = c
                row = dict(id=k, group=why, flares=up, dips=down, dips_per_flare=round(down / max(up, 1), 3), flares_per_day=round(rate.get(k, np.nan), 2), rot_period_d=rows.get(k, {}).get('rot_period_d', ''), files=files)
                out.append(row); w.writerow(row); fh.flush()
                if (n + 1) % 100 == 0:
                    print('%d of %d done' % (n + 1, len(todo)), flush=True)
    if not out:
        sys.exit('nothing done')
    for g in sorted({o['group'] for o in out}):
        v = np.array([o['dips_per_flare'] for o in out if o['group'] == g])
        print('%-18s %3d stars: dips per flare median %.2f; below 0.1: %d; 0.1 to 0.3: %d; 0.3 to 0.6: %d; above 0.6: %d' % (g, len(v), np.median(v), (v < 0.1).sum(), ((v >= 0.1) & (v < 0.3)).sum(), ((v >= 0.3) & (v < 0.6)).sum(), (v >= 0.6).sum()))
