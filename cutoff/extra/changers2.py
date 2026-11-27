#!/usr/bin/env python3
"""changers2.py: a second look at the stars that changed between two visits in one detector alone. Written 20 November 2026.

    python extra/changers2.py kepler north mid cap2 cap3 cap4 cap5

Reads each patch's search4_changes.csv (written by search4.py judge) and, for every star in it, goes back to the
star's single images. The two visits named in the list are compared wavelength by wavelength.

What a swarm with a cutoff near the join of the two detectors would give, if it covered more or less of its star
in one visit than in the other: the same change at every wavelength of detector 1, none in detector 2, at any
time within the visit. What ordinary stars give: a change that shrinks smoothly towards the red (spots, pulsation,
dust) and carries on into detector 2; or a change that belongs to the days on which one detector happened to
photograph the star (a star that varies within weeks: a "visit" here is a season of up to several weeks, and the
two detectors photograph the star on different days of it).

Per star it prints and saves:
- the change in ten bands of wavelength, five per detector, with its uncertainty;
- how flat the change is across detector 1 (slope per micrometre) and its size in the bluest and reddest band;
- when each detector photographed the star in the two visits: middle day and length of each stay;
- the change within detector 1 when only days are used on which detector 2 also photographed the star (within
  3 days), and the same the other way round: if the change goes away there, it belongs to particular days;
- where on the detector the star was, and what Gaia says about it (variable, range, class);
- the same two visits in the clean stars within 0.75 degrees: if the exposures were at fault, the neighbours
  moved too.

The older extra/changers.py (17 November) looks at all stars together and takes off the slow drift of each
detector; this one looks at single stars.
"""
import csv, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search2
from search3 import rob

BANDS = ((0.745, 0.82, 1), (0.82, 0.89, 1), (0.89, 0.96, 1), (0.96, 1.03, 1), (1.03, 1.115, 1), (1.115, 1.20, 2), (1.20, 1.30, 2), (1.30, 1.41, 2), (1.41, 1.53, 2), (1.53, 1.66, 2))
NEAR = 3.0          # days


def med(v):
    """Middle and its uncertainty."""
    v = np.asarray(v, float)
    if len(v) < 2:
        return np.nan, np.nan
    return float(np.median(v)), float(1.2533 * max(np.std(v), 1e-4) / np.sqrt(len(v)))


def diff(res, sel_a, sel_b):
    a, ea = med(res[sel_a]); b, eb = med(res[sel_b])
    return 100 * (b - a), 100 * np.hypot(ea, eb), int(sel_a.sum()), int(sel_b.sum())


def look(name, row, G, cat_index, vari, Z):
    step, vis = G['step'], G['visits']
    s = cat_index[int(row['source_id'])]
    rows = G['rows']; a, b = np.searchsorted(G['starcol'], s), np.searchsorted(G['starcol'], s, side='right')
    r = rows[a:b]
    det, mjd = G['img']['det'][r['img']], G['img']['mjd'][r['img']]
    k, _ = search2.clean(r, det)
    w, f, d, t = r['wave'][k].astype(float), r['f5'][k].astype(float), det[k].astype(int), mjd[k].astype(float)
    x, y = r['x'][k].astype(float), r['y'][k].astype(float)
    o = step.fit(w, f, d.astype(float))
    res = f / o['base'] / (1 + o['join'] * (d == 2)) - 1
    keep = o['keep']
    lab = vis.visits(t)
    which = 1 if row['kind'] == 'detector 1 only' else 2
    # the two visits: nearest to the listed middle days of the changed detector
    mids = {v: np.mean(t[(lab == v) & (d == which) & keep]) for v in np.unique(lab) if ((lab == v) & (d == which) & keep).sum() >= vis.MIN}
    va = min(mids, key=lambda v: abs(mids[v] - float(row['mjd_a']))); vb = min(mids, key=lambda v: abs(mids[v] - float(row['mjd_b'])))
    A, B = (lab == va) & keep, (lab == vb) & keep
    out = {'patch': name, 'source_id': row['source_id'], 'kind': which, 'mjy': float(row['mjy']), 'bp_rp': float(row['bp_rp']), 'scatter': float(row['scatter_pct']),
           'listed_change': float(row['change_pct'])}
    bands = []
    for lo, hi, dd in BANDS:
        m = (w >= lo) & (w < hi) & (d == dd)
        bands.append(diff(res, A & m, B & m))
    out['bands'] = bands
    for dd in (1, 2):
        out['det%d' % dd] = diff(res, A & (d == dd), B & (d == dd))
    # slope of the change across the changed detector
    m = (d == which)
    wa, wb = w[A & m], w[B & m]
    if len(wa) >= 6 and len(wb) >= 6:
        # change against wavelength: compare each image of visit b with the middle of visit a's images within 0.03 um
        xs, ys = [], []
        for i in np.where(B & m)[0]:
            c = A & m & (abs(w - w[i]) <= 0.03)
            if c.sum() >= 1:
                xs.append(w[i]); ys.append(res[i] - np.median(res[c]))
        xs, ys = np.array(xs), np.array(ys)
        if len(xs) >= 8 and np.ptp(xs) > 0.1:
            cf = np.polyfit(xs - xs.mean(), ys, 1); rr = ys - np.polyval(cf, xs - xs.mean())
            se = np.std(rr) / (np.std(xs) * np.sqrt(len(xs)))
            out['slope'] = (100 * cf[0], 100 * se, len(xs))
            out['like_for_like'] = (100 * float(np.median(ys)), 100 * 1.2533 * float(np.std(ys)) / np.sqrt(len(ys)))
    # when did each detector photograph the star
    out['days'] = {}
    for tag, V in (('a', A), ('b', B)):
        for dd in (1, 2):
            tt = t[V & (d == dd)]
            out['days'][(tag, dd)] = (float(np.median(tt)), float(np.ptp(tt)), len(tt)) if len(tt) else (np.nan, np.nan, 0)
    # the change using only days shared by both detectors (within NEAR days)
    other = 3 - which
    def shared(V):
        t1, t2 = t[V & (d == which)], t[V & (d == other)]
        if not len(t1) or not len(t2):
            return np.zeros(len(t), bool), np.zeros(len(t), bool)
        n1 = np.array([np.min(abs(t2 - q)) <= NEAR for q in t])
        n2 = np.array([np.min(abs(t1 - q)) <= NEAR for q in t])
        return V & (d == which) & n1, V & (d == other) & n2
    a1, a2 = shared(A); b1, b2 = shared(B)
    out['shared_changed'] = diff(res, a1, b1); out['shared_other'] = diff(res, a2, b2)
    # within the changed visit: do early and late images of the changed detector agree?
    tb = t[B & (d == which)]
    if len(tb) >= 8 and np.ptp(tb) > 1.0:
        mid_t = np.median(tb)
        out['halves_b'] = diff(res, B & (d == which) & (t <= mid_t), B & (d == which) & (t > mid_t))
    ta = t[A & (d == which)]
    if len(ta) >= 8 and np.ptp(ta) > 1.0:
        mid_t = np.median(ta)
        out['halves_a'] = diff(res, A & (d == which) & (t <= mid_t), A & (d == which) & (t > mid_t))
    out['xy'] = {(tag, dd): (float(np.median(x[V & (d == dd)])), float(np.median(y[V & (d == dd)]))) if (V & (d == dd)).any() else (np.nan, np.nan) for tag, V in (('a', A), ('b', B)) for dd in (1, 2)}
    v = vari.get(int(row['source_id']))
    out['gaia'] = (v['range_mag_g_fov'], v['best_class_name'] or 'no class', v['best_class_score']) if v else None
    out['visits'] = len(mids)
    # the neighbours: clean stars within 0.75 degrees, the same two visits (middle day of the changed detector within 4 days)
    ra0, dec0 = float(row['ra']), float(row['dec'])
    near = (abs(Z['dec'] - dec0) < 0.75) & (abs((Z['ra'] - ra0) * np.cos(np.radians(dec0))) < 0.75) & Z['clean'] & (Z['source_id'] != int(row['source_id']))
    L = Z['levels'][near]; tv = L[:, 4]
    ch = []
    for q in range(len(L)):
        ia = np.where(abs(tv[q] - mids[va]) <= 4)[0]; ib = np.where(abs(tv[q] - mids[vb]) <= 4)[0]
        if len(ia) and len(ib):
            ch.append((L[q, 0, ib[0]] - L[q, 0, ia[0]], L[q, 2, ib[0]] - L[q, 2, ia[0]]))
    ch = np.array(ch) if ch else np.zeros((0, 2))
    c = ch[:, which - 1]
    out['neigh'] = (len(c), float(np.median(c)) if len(c) else np.nan, float(rob(c)) if len(c) > 3 else np.nan, int((np.sign(c) == np.sign(out['listed_change'])).sum() if len(c) else 0),
                    int((abs(c) >= 4).sum()) if len(c) else 0)
    return out


def main():
    names = sys.argv[1:]
    allout = []
    for name in names:
        path = os.path.join(P.out_dir(name), 'search4_changes.csv')
        rows = list(csv.DictReader(open(path)))
        if not rows:
            continue
        search2.init(name)
        G = search2._G; G['starcol'] = np.array(G['rows']['star'])
        cat = P.load_catalogue(name); index = {int(s): i for i, s in enumerate(cat['source_id'])}
        z = np.load(os.path.join(P.out_dir(name), 'search3.npz'))
        Z = {k_: z[k_] for k_ in ('ra', 'dec', 'source_id', 'levels', 'images', 'mjy', 'scatter', 'f75')}
        kk = (Z['images'] >= 70) & (Z['mjy'] >= 6) & (Z['mjy'] <= 90) & (Z['scatter'] <= 4)
        Z['clean'] = kk & (Z['f75'] <= np.median(Z['f75'][kk]) + 3 * rob(Z['f75'][kk]))
        vari = {}
        vp = os.path.join(P.CAT, 'vari_%s.csv' % name)
        if os.path.exists(vp):
            for r in csv.DictReader(open(vp)):
                vari[int(r['source_id'])] = r
        for row in rows:
            try:
                allout.append(look(name, row, G, index, vari, Z))
            except Exception as e:
                print('%s %s: could not be looked at (%s %s)' % (name, row['source_id'], type(e).__name__, str(e)[:60]))
    f = lambda q: '%+5.1f(%3.1f)' % (q[0], q[1]) if np.isfinite(q[0]) else '      .   '
    print('%d stars looked at' % len(allout))
    print('change between the two visits in ten bands, percent (uncertainty); bands: ' + ' '.join('%.2f-%.2f' % (lo, hi) for lo, hi, _ in BANDS))
    for kind in (1, 2):
        print('\n===== changed in detector %d alone =====' % kind)
        for o in [q for q in allout if q['kind'] == kind]:
            print('%-7s %-19s %5.1f mJy BP-RP %4.2f | %s || %s' % (o['patch'], o['source_id'], o['mjy'], o['bp_rp'], ' '.join(f(q) for q in o['bands'][:5]), ' '.join(f(q) for q in o['bands'][5:])))
            sl = o.get('slope'); lf = o.get('like_for_like')
            g = o['gaia']
            print('      det1 %s det2 %s | like for like %s | slope across the changed detector %s per um | shared days: changed det %s (n %d, %d), other %s | halves of visit a %s, of b %s' % (
                f(o['det1']), f(o['det2']), f(lf) if lf else '.', ('%+.0f(%.0f)' % (sl[0], sl[1])) if sl else '.', f(o['shared_changed']), o['shared_changed'][2], o['shared_changed'][3], f(o['shared_other']),
                f(o['halves_a']) if 'halves_a' in o else '.', f(o['halves_b']) if 'halves_b' in o else '.'))
            dy = o['days']
            print('      days: visit a det1 %.1f (stay %.1f d, %d img) det2 %.1f (%.1f d, %d) | visit b det1 %.1f (%.1f d, %d) det2 %.1f (%.1f d, %d) | visits %d | Gaia: %s' % (
                dy[('a', 1)][0], dy[('a', 1)][1], dy[('a', 1)][2], dy[('a', 2)][0], dy[('a', 2)][1], dy[('a', 2)][2], dy[('b', 1)][0], dy[('b', 1)][1], dy[('b', 1)][2],
                dy[('b', 2)][0], dy[('b', 2)][1], dy[('b', 2)][2], o['visits'], ('variable, G range %s mag, %s %s' % g) if g else 'not listed as variable'))
            nb = o['neigh']
            print('      neighbours within 0.75 deg with the same two visits: %d; their change in that detector: middle %+.1f%%, spread %.1f%%; %d of them moved the same way, %d by 4%% or more' % nb)
    np.save(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'changers.npy'), np.array(allout, dtype=object), allow_pickle=True)


if __name__ == '__main__':
    main()
