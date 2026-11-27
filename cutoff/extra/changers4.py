#!/usr/bin/env python3
"""changers4.py: is the change of a star between two visits a change of the sky estimate around it? Written 20 November 2026.

    python extra/changers4.py          # needs changers.npy (changers2.py) and changers3.txt (changers3.py)

A star's brightness is the sum over a box of 5 x 5 pixels minus the sky level estimated from a ring of pixels
around it. For a faint star in a crowded field the ring holds other stars, and how much of their light it holds
depends on how the detector lay on the sky. If the sky estimate is too high by 0.01 MJy/sr, the star comes out
0.22 mJy too faint: 2.2% of a star of 10 mJy.

For each star of the list: the sky estimate around it in the two visits (middle over the images of the detector
that changed), the change of brightness that this difference alone would make if the true sky had not changed,
and the measured change. Also how the star's light is shared between the boxes of 3, 5 and 7 pixels in the two
visits: a neighbour moving in or out of a box shows there.
"""
import os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search2

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MJY_PER_SKY = 25 * 37.8 / 206264.806 ** 2 * 1e9      # mJy in the 5 x 5 box per MJy/sr of sky (pixels of 6.15 arc seconds)


def main():
    A = list(np.load(os.path.join(HERE, 'changers.npy'), allow_pickle=True))
    ratio = {}
    kind = 0
    for l in open(os.path.join(HERE, 'changers3.txt')):
        if l.startswith('====='):
            kind = 1 if 'detector 1 alone' in l else 2; continue
        m = re.match(r'(\w+)\s+(\d{15,})\s+[\d.]+\s+[\d.]+ \|\s+([+-][\d.]+)\s+[\d.]+ \|\s+([+-][\d.]+)\s+([\d.]+)\s+\d+\s+([+-][\d.]+) \|', l)
        if m:
            ratio[m.group(2)] = (float(m.group(4)), float(m.group(5)), float(m.group(6)))
    out = []
    for name in ('kepler', 'north', 'mid', 'cap2', 'cap3', 'cap4', 'cap5'):
        stars = [o for o in A if o['patch'] == name]
        if not stars:
            continue
        search2.init(name); G = search2._G; step, vis = G['step'], G['visits']
        cat = P.load_catalogue(name); index = {int(s): i for i, s in enumerate(cat['source_id'])}
        col = np.array(G['rows']['star'])
        for o in stars:
            s = index[int(o['source_id'])]
            a, b = np.searchsorted(col, s), np.searchsorted(col, s, side='right')
            r = G['rows'][a:b]; det, mjd = G['img']['det'][r['img']], G['img']['mjd'][r['img']]
            k, _ = search2.clean(r, det)
            rr = r[k]; d, t = det[k], mjd[k].astype(float)
            w, f = rr['wave'].astype(float), rr['f5'].astype(float)
            fit = step.fit(w, f, d.astype(float)); keep = fit['keep']
            res = 100 * (f / fit['base'] / (1 + fit['join'] * (d == 2)) - 1)
            lab = vis.visits(t); which = o['kind']
            mids = {v: np.median(t[(lab == v) & (d == which) & keep]) for v in np.unique(lab) if ((lab == v) & (d == which) & keep).sum() >= vis.MIN}
            va = min(mids, key=lambda v: abs(mids[v] - o['days'][('a', which)][0])); vb = min(mids, key=lambda v: abs(mids[v] - o['days'][('b', which)][0]))
            q = {}
            for tag, v in (('a', va), ('b', vb)):
                m = (lab == v) & (d == which) & keep
                q[tag] = (np.median(rr['bkg'][m]), np.median(rr['rms'][m]), np.median(rr['f3'][m] / f[m]), np.median(rr['f7'][m] / f[m]), np.median(res[m]), np.median(f[m]) / 1e3)
            dsky = float(q['b'][0] - q['a'][0]); flux = float(np.median(f[d == which])) / 1e3
            sky_change = -100 * MJY_PER_SKY * dsky / flux
            c1 = float(q['b'][4] - q['a'][4])
            out.append(dict(o=o, c1=c1, dsky=dsky, sky=(float(q['a'][0]), float(q['b'][0])), sky_change=sky_change, flux=flux, inner=(float(q['a'][2]), float(q['b'][2])), outer=(float(q['a'][3]), float(q['b'][3])),
                            rms=(float(q['a'][1]), float(q['b'][1])), part=ratio.get(str(o['source_id']))))
    print('%d stars. c1: change of the star between the two visits, percent. sky: the change that the difference of the sky estimates alone would make.' % len(out))
    print('patch   Gaia DR3              mJy |    c1    sky  left | sky a  sky b (MJy/sr) | inner share a b | outer/middle a b | partner c4 +- ratio | Gaia')
    for kind in (1, 2):
        rows = [x for x in out if x['o']['kind'] == kind]
        rows.sort(key=lambda x: -abs(x['sky_change'] / x['c1']) if abs(x['c1']) > 0 else 0)
        print('--- changed in detector %d alone' % kind)
        for x in rows:
            o = x['o']; p = x['part']; g = o['gaia']
            print('%-7s %-19s %5.1f | %+5.1f %+6.1f %+5.1f | %.3f %.3f | %.3f %.3f | %.3f %.3f | %s | %s' % (
                o['patch'], o['source_id'], x['flux'], x['c1'], x['sky_change'], x['c1'] - x['sky_change'], x['sky'][0], x['sky'][1],
                x['inner'][0], x['inner'][1], x['outer'][0], x['outer'][1], ('%+5.1f %3.1f %+5.2f' % p) if p else '    .   .     .', 'variable' if g else 'not listed'))
    c1 = np.array([x['c1'] for x in out if x['o']['kind'] == 1]); sk = np.array([x['sky_change'] for x in out if x['o']['kind'] == 1])
    fr = sk / c1
    print('\ndetector 1 (%d stars): the sky estimates alone would make %d%% of the change in the middle; share between 0.5 and 1.5 of the change: %d stars; below 0.25: %d stars; opposite sign: %d' % (
        len(c1), round(100 * np.median(fr)), ((fr >= 0.5) & (fr <= 1.5)).sum(), (abs(fr) < 0.25).sum(), (fr < -0.25).sum()))
    cc = np.corrcoef(c1, sk)[0, 1]
    print('correlation between the measured change and the sky-made change: %.2f' % cc)
    have = [x for x in out if x['o']['kind'] == 1 and x['part']]
    R = np.array([x['part'][2] for x in have]); F = np.array([x['sky_change'] / x['c1'] for x in have])
    for lab, m in (('partner ratio below 0.2', R < 0.2), ('partner ratio 0.2 to 0.7', (R >= 0.2) & (R < 0.7)), ('partner ratio 0.7 and more', R >= 0.7)):
        print('   %-26s %2d stars: sky-made share of the change, middle %+.2f (16th to 84th percentile %+.2f to %+.2f)' % (lab + ':', m.sum(), np.median(F[m]), np.percentile(F[m], 16), np.percentile(F[m], 84)))
    np.save(os.path.join(HERE, 'changers4.npy'), np.array([(str(x['o']['source_id']), x['o']['kind'], x['c1'], x['sky_change'], x['flux']) for x in out], dtype=object), allow_pickle=True)


if __name__ == '__main__':
    main()
