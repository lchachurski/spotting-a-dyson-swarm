#!/usr/bin/env python3
"""The owner's question of 30 November 2026: what if the step is not the same after every flare, but grows with the flare?

Such a reflex fails the energy check ("the same height after the smaller and the larger half of the flares") by design.
This asks, from saved tables only (no fitting, nothing downloaded): what would the final search have flagged without
that check? The pass mark is set the same way as in the final search (the score that a star meeting the remaining
checks reaches in 5% of the simulated searches, test 13), once with all checks and once without the energy check.

    cd flarestack && FLARESTACK_REPAIR=1 .venv/bin/python extra/graded_check.py
"""
import csv, os, sys
import numpy as np
os.environ['FLARESTACK_REPAIR'] = '1'
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import afterglow as ag

LEVEL, ROT, ENOUGH, SAME, REPEAT = 1, 2, 4, 8, 16
ALL, NO_ENERGY = LEVEL | ROT | ENOUGH | SAME | REPEAT, LEVEL | ROT | ENOUGH | REPEAT
num = lambda x: float(x) if x not in ('', 'None', 'nan', None) else np.nan


def real_stars(rows, need, cut):
    """Real stars of the final search that score `cut` or more and meet the checks in `need`."""
    out = []
    for r in rows:
        for w in ('short', 'long'):
            z = num(r.get('z_' + w))
            if not np.isfinite(z) or z < cut or num(r.get('n_' + w)) < ag.HALF_MIN:
                continue
            rot = num(r['rot_h'])
            if ag.verdict(z, num(r['end_%s_h' % w]), num(r['level_' + w]), rot if np.isfinite(rot) else None, cut) != 'ok':
                continue
            if r['repeatable_' + w] != 'yes' or (need & SAME and r['same_every_time_' + w] != 'yes'):
                continue
            out.append(dict(id=r['id'], w=w, z=z, n=r['n_' + w], end=r['end_%s_h' % w], small=r['step_small_%s_ppm' % w], big=r['step_big_%s_ppm' % w],
                            zs=r['z_small_' + w], zb=r['z_big_' + w]))
    return sorted(out, key=lambda x: -x['z'])


for mission, d, sim in (('TESS', 'out_v3', 'out_luck/repaired/tess_jitter0.25_scatter0.npz'), ('Kepler', 'out_kepler', 'out_luck/repaired/kepler_jitter0.25_scatter0.npz')):
    S = np.load(sim, allow_pickle=True)
    Z, F = S['z'].astype(float), S['flags']
    have = np.isfinite(Z)
    rows = list(csv.DictReader(open(os.path.join(d, 'stage2_repaired.csv'))))
    print('== %s: %d stars, %d simulated searches' % (mission, len(rows), Z.shape[2]))
    marks = {}
    for name, need in (('all five checks', ALL), ('without the energy check', NO_ENERGY)):
        ok = have & ((F & need) == need)
        marks[name] = T = float(np.percentile(np.where(ok, Z, -np.inf).max(axis=(0, 1)), 95))    # the best passing star of each simulated search
        print('   %-26s pass mark %.2f' % (name + ':', T))
        best = real_stars(rows, need, 7.0)
        cuts = [7.0, 8.0, marks['all five checks'], T] + ([best[0]['z']] if best else [])
        for cut in sorted(set(cuts)):
            sim_n = (ok & (Z >= cut)).any(1).sum(0)                 # simulated stars per search (a star counts once)
            real = real_stars(rows, need, cut)
            print('      score >= %.2f: real stars %d; simulated afterglows give %.2f per search, one or more in %.1f%% of searches'
                  % (cut, len({x['id'] for x in real}), sim_n.mean(), 100 * (sim_n >= 1).mean()))
            for x in real:
                print('         %s %s window: score %.2f, %s flares, end %s h; smaller half %s ppm (score %s), larger half %s ppm (score %s)'
                      % (x['id'], x['w'], x['z'], x['n'], x['end'], x['small'], x['zs'], x['big'], x['zb']))
    # the stars that the final search dropped on the energy check: do they pass the date check?
    T = marks['all five checks']
    for r in rows:
        for w in ('short', 'long'):
            z = num(r.get('z_' + w))
            if np.isfinite(z) and z >= T and num(r.get('n_' + w)) >= ag.HALF_MIN and r['same_every_time_' + w] != 'yes':
                rot = num(r['rot_h'])
                if ag.verdict(z, num(r['end_%s_h' % w]), num(r['level_' + w]), rot if np.isfinite(rot) else None, T) == 'ok':
                    print('   dropped on the energy check: %s %s window, score %.2f; date check passed: %s (earlier half %s ppm, later half %s ppm)'
                          % (r['id'], w, z, r['repeatable_' + w], r['step_early_%s_ppm' % w], r['step_late_%s_ppm' % w]))
