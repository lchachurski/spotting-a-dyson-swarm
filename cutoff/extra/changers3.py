#!/usr/bin/env python3
"""changers3.py: did the stars that changed in one detector alone also change at 2.4 to 4.4 micrometres at the same moments?

    python spectra.py batch --list changers_list.txt --out out_changers --det 4,5      # the images, once (about 5 GB read)
    python extra/changers2.py kepler north mid cap2 cap3 cap4 cap5                      # writes changers.npy
    python extra/changers3.py

SPHEREx photographs a star through two detectors at once: whenever detector 1 (0.75 to 1.11 micrometres) has
the star, detector 4 (2.42 to 3.82) has it too, in the same exposure; detector 2 (1.10 to 1.65) is paired with
detector 5 (3.82 to 4.42). So for a star that changed between two visits in detector 1 alone, detector 4 saw
the star at the very same moments, at wavelengths three times longer. That takes the timing out of the question
(detectors 1 and 2 photograph a star about 9 days apart within a visit) and leaves the colour of the change.

What each reading gives:
- the star itself changed (spots, pulsation, an eclipse, dust): the longer wavelength changes too, by about half
  as much for a change of temperature and by the same for something that blocks all colours;
- the change is confined to the short wavelengths (a fault of that detector, or a blocker that is see-through
  beyond a cutoff): nothing at the longer wavelength.

Rule, fixed before the numbers were looked at. With c1 the change in the detector that changed and c4 the change
in its partner, both measured like for like (each image of the later visit against the earlier visit's images at
the same wavelength), and s4 the uncertainty of c4:
- "the star changed" if c4 has the sign of c1, is at least 3 s4, and is at least a quarter of c1;
- "confined to the short wavelengths" if |c4| + 2 s4 is at most a quarter of |c1|;
- "cannot tell" otherwise.
"""
import csv, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import visits as vis

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIN = {4: 0.12, 5: 0.06}        # micrometres: images count as "the same wavelength" within this
QUARTER = 0.25


def partner_change(path, det, mid_a, mid_b):
    rows = [r for r in csv.DictReader(open(path)) if int(r['det']) == det]
    if not rows:
        return None
    t = np.array([float(r['mjd']) for r in rows]); w = np.array([float(r['wave_um']) for r in rows]); f = np.array([float(r['f5_ujy']) for r in rows])
    f3 = np.array([float(r['f3_ujy']) for r in rows])
    ok = (np.array([int(r['bad_ap']) for r in rows]) == 0) & (np.array([int(r['bad_core']) for r in rows]) == 0) & (f > 0)
    if ok.sum() >= 10:
        share = f3[ok] / f[ok]; m = np.median(share); s = max(1.4826 * np.median(abs(share - m)), 0.01)
        ok[ok] &= abs(share - m) <= 4 * s
    t, w, f = t[ok], w[ok], f[ok]
    if len(t) < 8:
        return None
    lab = vis.visits(t)
    mids = {v: float(np.mean(t[lab == v])) for v in np.unique(lab) if (lab == v).sum() >= 4}
    if len(mids) < 2:
        return None
    va = min(mids, key=lambda v: abs(mids[v] - mid_a)); vb = min(mids, key=lambda v: abs(mids[v] - mid_b))
    if va == vb or abs(mids[va] - mid_a) > 12 or abs(mids[vb] - mid_b) > 12:
        return None
    A, B = lab == va, lab == vb
    d = []
    for i in np.where(B)[0]:
        c = A & (abs(w - w[i]) <= WIN[det])
        if c.sum() >= 1:
            d.append(f[i] / np.median(f[c]) - 1)
    d = np.array(d)
    if len(d) < 4:
        return None
    return 100 * float(np.median(d)), 100 * 1.2533 * float(np.std(d)) / np.sqrt(len(d)), len(d), int(A.sum()), int(B.sum()), float(np.median(f)) / 1000


def main():
    A = list(np.load(os.path.join(HERE, 'changers.npy'), allow_pickle=True))
    out, tally = [], {}
    for o in A:
        det = 4 if o['kind'] == 1 else 5
        path = os.path.join(HERE, 'out_changers', '%s_%s.csv' % (o['patch'], o['source_id']))
        lf = o.get('like_for_like')
        c1, s1 = (lf if lf else o['det%d' % o['kind']][:2])
        mid_a, mid_b = o['days'][('a', o['kind'])][0], o['days'][('b', o['kind'])][0]
        r = partner_change(path, det, mid_a, mid_b) if os.path.exists(path) else None
        g = o['gaia']
        try:
            rng = float(g[0]) if g else np.nan
        except ValueError:
            rng = np.nan
        if r is None:
            verdict = 'no partner images'
        else:
            c4, s4 = r[0], r[1]
            if np.sign(c4) == np.sign(c1) and abs(c4) >= 3 * s4 and abs(c4) >= QUARTER * abs(c1):
                verdict = 'the star changed'
            elif abs(c4) + 2 * s4 <= QUARTER * abs(c1):
                verdict = 'confined to the short wavelengths'
            else:
                verdict = 'cannot tell'
        key = (o['kind'], 'Gaia variable' if g else 'not listed by Gaia', verdict)
        tally[key] = tally.get(key, 0) + 1
        out.append((o, c1, s1, r, verdict, rng))
    print('%d stars. Change in the detector that changed (c1) and in its partner at 2.4 to 4.4 micrometres, same exposures (c4), percent' % len(out))
    for kind in (1, 2):
        print('\n===== changed in detector %d alone; partner is detector %d =====' % (kind, 4 if kind == 1 else 5))
        print('patch   Gaia DR3              mJy  BP-RP |    c1  +-  |    c4  +-   pairs  c4/c1 | partner mJy | Gaia                        | verdict')
        rows = [x for x in out if x[0]['kind'] == kind]
        rows.sort(key=lambda x: (x[4], -abs(x[1])))
        for o, c1, s1, r, verdict, rng in rows:
            g = o['gaia']
            print('%-7s %-19s %5.1f %5.2f | %+5.1f %3.1f | %s | %-27s | %s' % (
                o['patch'], o['source_id'], o['mjy'], o['bp_rp'], c1, s1,
                ('%+5.1f %3.1f %6d  %+5.2f | %6.1f     ' % (r[0], r[1], r[2], r[0] / c1, r[5])) if r else '    .   .      .      . |      .     ',
                ('variable, range %.3f, %s' % (rng, g[1])) if g else 'not listed', verdict))
    print('\ntally (detector, Gaia, verdict): number')
    for k in sorted(tally):
        print('   detector %d, %-18s %-34s %3d' % (k[0], k[1] + ',', k[2], tally[k]))
    ratio = np.array([x[3][0] / x[1] for x in out if x[3] is not None and x[0]['kind'] == 1])
    print('\ndetector 1 changers with partner images: %d; c4/c1: median %.2f, 16th to 84th percentile %.2f to %.2f' % (len(ratio), np.median(ratio), np.percentile(ratio, 16), np.percentile(ratio, 84)))
    gv = np.array([x[3][0] / x[1] for x in out if x[3] is not None and x[0]['kind'] == 1 and x[0]['gaia']])
    ng = np.array([x[3][0] / x[1] for x in out if x[3] is not None and x[0]['kind'] == 1 and not x[0]['gaia']])
    if len(gv) and len(ng):
        print('   listed as variable by Gaia (%d): median c4/c1 %.2f; not listed (%d): median %.2f' % (len(gv), np.median(gv), len(ng), np.median(ng)))


if __name__ == '__main__':
    main()
