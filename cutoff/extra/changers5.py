#!/usr/bin/env python3
"""changers5.py: did the star's own core change, or the light in the outer part of the measuring box? Written 20 November 2026.

    python extra/changers5.py          # needs changers.npy (changers2.py)

Every image gives three sums around the star: boxes of 3, 5 and 7 pixels (19, 31 and 43 arc seconds). The search
uses the 5-pixel box. A star that really changed, changes in the 3-pixel box by the same share. If a neighbour's
light moved into or out of the 5-pixel box, because the detector lay differently on the sky in the two visits,
the 3-pixel box holds still and the ring between the two boxes carries the change.

For each star: the change between the two visits, like for like (each image of the later visit against the
earlier visit's images within 0.03 micrometres), in the 5-pixel box, in the 3-pixel box, and in the ring between
them as a share of the star's light.

Rule, fixed before the numbers were looked at, with c5 and c3 the two changes and s3 the uncertainty of c3:
- "the core changed" if c3 has the sign of c5, is at least 3 s3 and at least 0.6 of c5;
- "the core held still" if |c3| + 2 s3 is at most 0.4 of |c5|;
- "cannot tell" otherwise.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search2

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def lfl(w, v, A, B, win=0.03):
    d = []
    for i in np.where(B)[0]:
        c = A & (abs(w - w[i]) <= win)
        if c.sum() >= 1 and np.median(v[c]) > 0:
            d.append(v[i] / np.median(v[c]) - 1)
    d = np.array(d)
    if len(d) < 4:
        return np.nan, np.nan, len(d)
    return 100 * float(np.median(d)), 100 * 1.2533 * float(np.std(d)) / np.sqrt(len(d)), len(d)


def main():
    A_ = list(np.load(os.path.join(HERE, 'changers.npy'), allow_pickle=True))
    out = []
    for name in ('kepler', 'north', 'mid', 'cap2', 'cap3', 'cap4', 'cap5'):
        stars = [o for o in A_ if o['patch'] == name]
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
            w, f5, f3, f7 = rr['wave'].astype(float), rr['f5'].astype(float), rr['f3'].astype(float), rr['f7'].astype(float)
            fit = step.fit(w, f5, d.astype(float)); keep = fit['keep']
            lab = vis.visits(t); which = o['kind']
            mids = {v: np.median(t[(lab == v) & (d == which) & keep]) for v in np.unique(lab) if ((lab == v) & (d == which) & keep).sum() >= vis.MIN}
            va = min(mids, key=lambda v: abs(mids[v] - o['days'][('a', which)][0])); vb = min(mids, key=lambda v: abs(mids[v] - o['days'][('b', which)][0]))
            Am, Bm = (lab == va) & (d == which) & keep, (lab == vb) & (d == which) & keep
            c5 = lfl(w, f5, Am, Bm); c3 = lfl(w, f3, Am, Bm)
            ring = lfl(w, f5, Am, Bm)[0] * 0  # placeholder, replaced below
            share_a, share_b = np.median((f5[Am] - f3[Am]) / f5[Am]), np.median((f5[Bm] - f3[Bm]) / f5[Bm])
            out7_a, out7_b = np.median((f7[Am] - f5[Am]) / f5[Am]), np.median((f7[Bm] - f5[Bm]) / f5[Bm])
            if not np.isfinite(c3[0]) or not np.isfinite(c5[0]):
                verdict = 'cannot tell'
            elif np.sign(c3[0]) == np.sign(c5[0]) and abs(c3[0]) >= 3 * c3[1] and abs(c3[0]) >= 0.6 * abs(c5[0]):
                verdict = 'the core changed'
            elif abs(c3[0]) + 2 * c3[1] <= 0.4 * abs(c5[0]):
                verdict = 'the core held still'
            else:
                verdict = 'cannot tell'
            out.append(dict(o=o, c5=c5, c3=c3, share=(float(share_a), float(share_b)), out7=(float(out7_a), float(out7_b)), verdict=verdict))
    print('%d stars. Change between the two visits, like for like, percent: in the 5-pixel box (c5) and in the 3-pixel box (c3).' % len(out))
    print('patch   Gaia DR3              mJy |    c5  +-  |    c3  +-  c3/c5 | light between the 3- and 5-pixel boxes, share of the star: a  b | between 5 and 7: a  b | Gaia       | verdict')
    tally = {}
    for kind in (1, 2):
        print('--- changed in detector %d alone' % kind)
        rows = [x for x in out if x['o']['kind'] == kind]; rows.sort(key=lambda x: (x['verdict'], -abs(x['c5'][0])))
        for x in rows:
            o = x['o']; g = bool(o['gaia'])
            print('%-7s %-19s %5.1f | %+5.1f %3.1f | %+5.1f %3.1f %+5.2f | %+.3f %+.3f | %+.3f %+.3f | %-10s | %s' % (o['patch'], o['source_id'], o['mjy'], x['c5'][0], x['c5'][1], x['c3'][0], x['c3'][1],
                  x['c3'][0] / x['c5'][0] if x['c5'][0] else np.nan, x['share'][0], x['share'][1], x['out7'][0], x['out7'][1], 'variable' if g else 'not listed', x['verdict']))
            key = (kind, 'Gaia variable' if g else 'not listed', x['verdict']); tally[key] = tally.get(key, 0) + 1
    print('\ntally (detector, Gaia, verdict): number')
    for k_ in sorted(tally):
        print('   detector %d, %-14s %-20s %3d' % (k_[0], k_[1] + ',', k_[2], tally[k_]))
    np.save(os.path.join(HERE, 'changers5.npy'), np.array([(str(x['o']['source_id']), x['o']['patch'], x['o']['kind'], x['c5'][0], x['c5'][1], x['c3'][0], x['c3'][1], x['verdict'], bool(x['o']['gaia'])) for x in out], dtype=object), allow_pickle=True)


if __name__ == '__main__':
    main()
