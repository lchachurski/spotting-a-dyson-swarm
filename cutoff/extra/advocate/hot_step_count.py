#!/usr/bin/env python3
"""hot_step_count.py: how many hot stars show a step of 5% or more near 0.86 micrometres? (test 09 of idea 3, round 2)

    cd cutoff && ../flarestack/.venv/bin/python -B extra/advocate/hot_step_count.py

The paper said "half of all hot stars show a step of 5% or more near 0.86 um ... among cooler stars of nearly the same
color, one in a thousand does". The note it came from (test 03, the part on star E) says something else: among 308 stars
bluer than BP-RP 0.25 in four patches the fitted step at 0.86 um has a MIDDLE VALUE of +4.0 to +5.5% by patch. This
script counts, from the saved tables only (search3.npz: fitted depth at each trial cutoff, stored as a fraction;
search6_groups.npz: the judged stars and the search's hot group). Writes nothing.
"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
import patch as P

PATCHES = ('kepler', 'north', 'mid', 'cap2', 'cap3', 'cap4', 'cap5')
FOUR = ('north', 'mid', 'cap2', 'cap3')                      # the four patches of test 03
pool = {}


def line(tag, d):
    d = d[np.isfinite(d)]
    if len(d) == 0:
        return '%-34s none' % tag
    return '%-34s %6d stars: middle %+5.1f%%, 5%% or more in %5.2f%% (%d), 3%% or more in %5.1f%%, 8%% or more in %5.2f%% (%d)' % (
        tag, len(d), np.median(d), 100 * np.mean(d >= 5), int(np.sum(d >= 5)), 100 * np.mean(d >= 3), 100 * np.mean(d >= 8), int(np.sum(d >= 8)))


for name in PATCHES:
    out = P.out_dir(name)
    z = np.load(os.path.join(out, 'search3.npz')); g = np.load(os.path.join(out, 'search6_groups.npz'))
    grid = z['grid']; i = int(np.argmin(np.abs(grid - 0.86)))
    near = (grid >= 0.84) & (grid <= 0.88)
    pos = {int(s): k for k, s in enumerate(z['star'])}
    judged = np.array([pos[int(s)] for s in g['judged_star']])
    hot = np.array([pos[int(s)] for s in g['hot_star'] if int(s) in pos], dtype=int)
    col = (z['bp'] - z['rp'])[judged]
    d86 = 100 * z['depth'][judged, i]                          # percent, at the trial cutoff nearest 0.86 um
    dmax = 100 * np.nanmax(z['depth'][judged][:, near], axis=1)  # the highest between 0.84 and 0.88 um
    ishot = np.isin(judged, hot)
    sets = {
        'bluer than BP-RP 0.25': col < 0.25,
        'the search\'s hot group': ishot,
        'BP-RP 0.25 to 0.7, not hot group': (col >= 0.25) & (col < 0.7) & ~ishot,
        'all other judged stars': ~ishot & (col >= 0.25),
    }
    print('%s (trial cutoff %.3f um; %d judged stars)' % (name, grid[i], len(judged)))
    for tag, k in sets.items():
        print('   ' + line(tag, d86[k]))
        pool.setdefault(tag, {}).setdefault(name, []).append((d86[k], dmax[k]))
print('\nPOOLED')
for label, names in (('the four patches of test 03', FOUR), ('the six patches away from the Milky Way', PATCHES[1:]), ('all seven', PATCHES)):
    print(label)
    for tag in pool:
        d = np.concatenate([pool[tag][n][0][0] for n in names]); m = np.concatenate([pool[tag][n][0][1] for n in names])
        print('   ' + line(tag, d))
        print('   ' + line('   same, highest of 0.84 to 0.88', m))
