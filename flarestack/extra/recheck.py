#!/usr/bin/env python3
"""Do the numbers come out the same again? Repeats a handful of stars of a finished search, one at a time on
a single processor core, and compares every number with the stored table.

    python extra/recheck.py out_v2 --n 12

A search that ran on 8 cores of a hot, busy machine must give exactly what a quiet rerun gives.
"""
import argparse, csv, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import afterglow as ag

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('out_dir'); ap.add_argument('--n', type=int, default=12)
    a = ap.parse_args()
    with open(os.path.join(a.out_dir, 'stage2.csv'), newline='') as fh:
        rd = csv.DictReader(fh); fields = rd.fieldnames; table = list(rd)
    thr = max(5.0, max(float(r[k]) for r in table for k in ('zc_short', 'zc_long') if r[k]) + 0.5)
    step = max(1, len(table) // a.n)
    pick = table[::step][:a.n] + [r for r in table if r['candidate']]
    same = 0
    for r in pick:
        path = os.path.join(a.out_dir, '%s_%s.npz' % (r['mission'], r['id']))
        buf = io.StringIO()
        csv.DictWriter(buf, fields).writerow(ag._limits((path, thr)))
        again = next(csv.DictReader(io.StringIO(','.join(fields) + '\r\n' + buf.getvalue())))
        diff = [k for k in fields if again[k] != r[k]]
        same += not diff
        if diff:
            print('%s %s differs in: %s' % (r['mission'], r['id'], ', '.join('%s (%s, stored %s)' % (k, again[k], r[k]) for k in diff[:6])))
    print('%d of %d stars repeated on one core give exactly the stored numbers (threshold %.2f, %d numbers per star)' % (same, len(pick), thr, len(fields)))
    sys.exit(0 if same == len(pick) else 1)
