#!/usr/bin/env python3
"""search.py: read the results of corridor.py and say which planets, if any, show a bump that passes the checks.

    python search.py out            # writes out/search.csv and prints the summary

A planet is a `candidate` only if it passes all of:

1. Score. The bump's height stands above the heights the same fit gives at 59 other phases of the orbit.
   Threshold: 5, or half a point above the highest score that chance alone reached in this run.
2. Both sides. The ramp before the transit and the ramp after it are both up, within a factor of 3 of each
   other. A lane is symmetric; a slow change of the star is not.
3. Repeats. The earlier half and the later half of the transits both show it, within a factor of 3.
   Needs 4 usable transits.

It also gives, for every planet, the smallest bump that would have reached the threshold, given the height
and the noise actually measured.
"""
import csv, glob, json, os, sys
import numpy as np

RATIO = 3.0
FIELDS = ['koi', 'kepid', 'name', 'disposition', 'period_d', 'duration_h', 'depth_ppm', 'kepmag', 'epochs', 'f_best', 'bump_ppm', 'z', 'z_chance', 'before_ppm', 'after_ppm',
          'early_ppm', 'late_ppm', 'epochs_up', 'verdict', 'found_f02_ppm', 'found_f03_ppm', 'found_f05_ppm', 'noise_f02_ppm', 'noise_f03_ppm', 'noise_f05_ppm']


def agree(a, b):
    return a is not None and b is not None and a > 0 and b > 0 and 1 / RATIO <= a / b <= RATIO


def verdict(s, thr):
    if s.get('z') is None or s['z'] < thr:
        return 'below threshold'
    if not agree(s.get('before_ppm'), s.get('after_ppm')):
        return 'not on both sides'
    if s.get('epochs', 0) < 4 or s.get('early_ppm') is None:
        return 'too few transits'
    if not agree(s.get('early_ppm'), s.get('late_ppm')):
        return 'not repeatable'
    return 'candidate'


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else 'out'
    stars = []
    for p in sorted(glob.glob(os.path.join(out, 'K*.json'))):
        s = json.load(open(p))
        if s.get('z') is not None and np.isfinite(s['z']):
            stars.append(s)
    zc = np.array([s['z_chance'] for s in stars if s.get('z_chance') is not None])
    z = np.array([s['z'] for s in stars])
    thr = max(5.0, float(zc.max()) + 0.5)
    rows = []
    for s in stars:
        r = {k: s.get(k) for k in FIELDS}
        r['z'], r['z_chance'] = round(s['z'], 2), None if s.get('z_chance') is None else round(s['z_chance'], 2)
        r['verdict'] = verdict(s, thr)
        for f, key in ((0.2, 'f02'), (0.3, 'f03'), (0.5, 'f05')):
            pf = next((x for x in s['per_f'] if abs(x['f'] - f) < 1e-9), None)
            if pf and pf.get('noise_ppm') and pf.get('bump_ppm') is not None:
                r['noise_%s_ppm' % key] = pf['noise_ppm']
                # the height a real bump would have needed, on top of what is there, to reach the threshold
                r['found_%s_ppm' % key] = round(max(0.0, thr * pf['noise_ppm'] - (pf['bump_ppm'] - pf['centre_ppm'])), 1)
        rows.append(r)
    with open(os.path.join(out, 'search.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, FIELDS); w.writeheader(); w.writerows(rows)
    q = lambda v: ' / '.join('%.1f' % x for x in np.percentile(v, [50, 90, 99, 100]))
    print('%d planets with a score' % len(rows))
    print('score at the transits     (median / 90%% / 99%% / highest): %s' % q(z))
    print('score from chance alone   (median / 90%% / 99%% / highest): %s' % q(zc))
    high = [r for r in rows if r['z'] >= thr]
    print('threshold %.1f: %d planets score above it' % (thr, len(high)))
    tally = {}
    for r in high:
        tally[r['verdict']] = tally.get(r['verdict'], 0) + 1
    print('   what became of them: ' + (', '.join('%s: %d' % kv for kv in sorted(tally.items(), key=lambda kv: -kv[1])) or 'none'))
    print('   candidates left: %d' % sum(r['verdict'] == 'candidate' for r in rows))
    for r in sorted(rows, key=lambda r: -r['z'])[:10]:
        print('   %-10s %-16s period %6.1f d  swarm at %.2f  bump %7s ppm  score %5.2f  epochs %-2s before %7s after %7s | early %7s late %7s -> %s' % (
            r['koi'], r['name'] or '', r['period_d'], r['f_best'], r['bump_ppm'], r['z'], r['epochs'], r['before_ppm'], r['after_ppm'], r['early_ppm'], r['late_ppm'], r['verdict']))
    print('smallest bump that would have reached the threshold (number of planets), and what share of the starlight the swarm would have to block for it:')
    for f, key in ((0.2, 'f02'), (0.3, 'f03'), (0.5, 'f05')):
        v = np.array([r['found_%s_ppm' % key] for r in rows if r.get('found_%s_ppm' % key) is not None])
        top = (1 - f) ** 2
        print('   swarm at %.1f: ' % f + ', '.join('<=%d ppm: %d' % (t, int((v <= t).sum())) for t in (50, 100, 200, 500, 1000, 2000)) + ', of %d planets; a swarm blocking 0.1%% of the light gives %d ppm, one blocking 1%% gives %d ppm' % (
            len(v), round(1000 * top), round(10000 * top)))


if __name__ == '__main__':
    main()
