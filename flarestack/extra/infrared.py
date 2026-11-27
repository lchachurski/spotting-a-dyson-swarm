#!/usr/bin/env python3
"""infrared.py: which infrared measurements exist for a flagged star, and did any fall in the hours after its big flares?

    python extra/infrared.py out_v2 --mission tess --id 176980970 --ra 101.6012 --dec -70.6342
    python extra/infrared.py out_kepler --mission kepler --id 6219880 --ra 296.02812 --dec 41.52169 --brief

Asks the NASA/IPAC Infrared Science Archive (IRSA, public, no account) for the star's entry in the AllWISE
catalogue (four bands: 3.4, 4.6, 12 and 22 micrometres, measured in 2010) and for every single exposure of
the WISE and NEOWISE surveys at its position (3.4 and 4.6 micrometres; 2010 to February 2011 and December 2013
to August 2024). The downloads go into data_ir/<mission>_<id>/ and are read as plain numbers only.

Then it lines the exposure times up with the peaks of the star's big flares (the flares the search used, from
the star's saved result file) and prints the exposures within 12 hours before and 12 hours after each peak.

Times: the flare peaks are barycentric (BTJD or BKJD), the exposures are in MJD (UTC). The two differ by up
to about 9 minutes, which does not matter for windows of hours.

Written on 19 November 2026 for idea 1, test 10.
"""
import argparse, csv, io, os, subprocess, sys
import numpy as np

TAP = 'https://irsa.ipac.caltech.edu/TAP/sync'
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SINGLE = (('neowiser_p1bs_psd', 'NEOWISE 2013 to 2024'), ('allsky_4band_p1bs_psd', 'WISE 2010, four bands'),
          ('allsky_3band_p1bs_psd', 'WISE 2010, three bands'), ('allsky_2band_p1bs_psd', 'WISE 2010 to 2011, two bands'))


def ask(query, path):
    if not os.path.exists(path):
        r = subprocess.run(['curl', '-s', '-m', '300', '--max-filesize', '50000000', TAP, '--data-urlencode', 'QUERY=' + query,
                            '--data-urlencode', 'FORMAT=CSV', '-o', path + '.part'], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit('the archive did not answer (curl exit %d)' % r.returncode)
        os.replace(path + '.part', path)
    text = open(path, encoding='utf-8', errors='replace').read()
    if not text.strip() or text.lstrip().startswith('<'):
        sys.exit('the archive answered with something that is not a table: %s' % text[:200].replace('\n', ' '))
    return list(csv.DictReader(io.StringIO(text)))


def num(row, key):
    try:
        return float(row[key])
    except (KeyError, TypeError, ValueError):
        return float('nan')


def rob(a):
    a = a[np.isfinite(a)]
    return 1.4826 * np.median(abs(a - np.median(a))) if len(a) > 2 else float('nan')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out'); ap.add_argument('--mission', required=True); ap.add_argument('--id', type=int, required=True)
    ap.add_argument('--ra', type=float, required=True); ap.add_argument('--dec', type=float, required=True)
    ap.add_argument('--radius', type=float, default=3.0, help='arc seconds')
    ap.add_argument('--brief', action='store_true', help='list only the flares that have an exposure within 12 hours')
    a = ap.parse_args()
    d = os.path.join(HERE, 'data_ir', '%s_%d' % (a.mission, a.id)); os.makedirs(d, exist_ok=True)
    cone = "CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1" % (a.ra, a.dec, a.radius / 3600)

    rows = ask('SELECT designation, ra, dec, w1mpro, w1sigmpro, w1snr, w2mpro, w2sigmpro, w2snr, w3mpro, w3sigmpro, w3snr, w4mpro, w4sigmpro, w4snr, '
               'cc_flags, ext_flg, ph_qual, w1m, w2m, w3m, w4m, j_m_2mass, j_msig_2mass, h_m_2mass, h_msig_2mass, k_m_2mass, k_msig_2mass '
               'FROM allwise_p3as_psd WHERE ' + cone, os.path.join(d, 'allwise.csv'))
    print('AllWISE catalogue (2010), within %.0f arc seconds: %d source(s)' % (a.radius, len(rows)))
    for r in rows:
        print('   %s  quality %s, contamination flags %s, extended %s; exposures used per band: %s, %s, %s, %s' % (
            r['designation'], r['ph_qual'], r['cc_flags'], r['ext_flg'], r['w1m'], r['w2m'], r['w3m'], r['w4m']))
        for b, um in (('w1', 3.4), ('w2', 4.6), ('w3', 12), ('w4', 22)):
            print('      %4.1f um: %7.3f +- %s mag, signal to noise %s' % (um, num(r, b + 'mpro'), r[b + 'sigmpro'] or 'none (an upper limit)', r[b + 'snr']))
        print('      2MASS J, H, K: %s +- %s, %s +- %s, %s +- %s' % (r['j_m_2mass'], r['j_msig_2mass'], r['h_m_2mass'], r['h_msig_2mass'], r['k_m_2mass'], r['k_msig_2mass']))
        w1, w2, w3, w4, k = (num(r, c) for c in ('w1mpro', 'w2mpro', 'w3mpro', 'w4mpro', 'k_m_2mass'))
        print('      colours: K-W1 %+.3f, W1-W2 %+.3f, W1-W3 %+.3f, W1-W4 %+.3f' % (k - w1, w1 - w2, w1 - w3, w1 - w4))

    mjd, m1, e1, m2, e2, src = [], [], [], [], [], []
    for table, label in SINGLE:
        extra = ', qual_frame, saa_sep, moon_masked, cc_flags' if table != 'x' else ''
        rows = ask('SELECT mjd, w1mpro, w1sigmpro, w2mpro, w2sigmpro%s FROM %s WHERE %s' % (extra, table, cone), os.path.join(d, table + '.csv'))
        good = [r for r in rows if num(r, 'qual_frame') > 0 and num(r, 'saa_sep') > 0 and r.get('moon_masked', '00')[:2] == '00']
        print('%s: %d exposures, %d of them of good quality (frame quality above 0, outside the radiation belt, no moonlight flag)' % (label, len(rows), len(good)))
        for r in good:
            mjd.append(num(r, 'mjd')); m1.append(num(r, 'w1mpro')); e1.append(num(r, 'w1sigmpro')); m2.append(num(r, 'w2mpro')); e2.append(num(r, 'w2sigmpro')); src.append(label)
    mjd, m1, e1, m2, e2 = (np.array(v) for v in (mjd, m1, e1, m2, e2)); src = np.array(src)
    o = np.argsort(mjd); mjd, m1, e1, m2, e2, src = mjd[o], m1[o], e1[o], m2[o], e2[o], src[o]
    if not len(mjd):
        print('no single exposures'); return
    visit = np.concatenate([[0], np.cumsum(np.diff(mjd) > 20)])
    print('\ngood single exposures: %d, from MJD %.1f to %.1f, in %d visits; a visit lasts %.1f days in the middle (longest %.1f) and holds %d exposures in the middle' % (
        len(mjd), mjd[0], mjd[-1], visit[-1] + 1, np.median([np.ptp(mjd[visit == v]) for v in range(visit[-1] + 1)]),
        max(np.ptp(mjd[visit == v]) for v in range(visit[-1] + 1)), np.median(np.bincount(visit))))
    for nm, m, e in (('3.4 um', m1, e1), ('4.6 um', m2, e2)):
        ok = np.isfinite(m) & np.isfinite(e)
        within = np.concatenate([m[ok & (visit == v)] - np.median(m[ok & (visit == v)]) for v in range(visit[-1] + 1) if (ok & (visit == v)).sum() >= 5])
        print('   %s: middle %.3f mag; one exposure is good to %.1f%% by its own error bar and scatters by %.1f%% within a visit; visit averages scatter by %.1f%%' % (
            nm, np.median(m[ok]), 100 * 0.921 * np.median(e[ok]), 100 * 0.921 * rob(within),
            100 * 0.921 * rob(np.array([np.median(m[ok & (visit == v)]) for v in range(visit[-1] + 1) if (ok & (visit == v)).sum() >= 5]))))

    z = np.load(os.path.join(a.out, '%s_%d.npz' % (a.mission, a.id)))
    zero = 56999.5 if a.mission == 'tess' else 54832.5
    print('\nbig flares the search used (long window): %d; all flares it used for the short window: %d' % (len(z['long_tpeak']), len(z['short_tpeak'])))
    for key, lab in (('long_tpeak', 'big flares'), ('short_tpeak', 'flares of the short window')):
        tp = z[key] + zero; ed = z[key.replace('tpeak', 'ed_s')]
        print('%s: peaks from MJD %.1f to %.1f' % (lab, tp.min(), tp.max()))
        hits = 0
        for t, e in zip(tp, ed):
            dt = (mjd - t) * 24
            near = np.where((dt > -12) & (dt < 12))[0]
            after = ((dt > 0) & (dt < 8)).sum()
            hits += after > 0
            inside = ((mjd[0] <= t) & (t <= mjd[-1]))
            gap = np.min(abs(mjd - t))
            if a.brief and not len(near):
                continue
            print('   peak MJD %.3f (equivalent duration %5.0f s): nearest exposure %7.1f days away; within 12 h before or after: %d; in the 8 h after: %d%s' % (
                t, e, gap, len(near), after, ('  -> hours after the peak: ' + ', '.join('%+.1f' % v for v in dt[near])) if len(near) else ''))
        print('   %d of %d peaks have an exposure in the 8 hours after them' % (hits, len(tp)))


if __name__ == '__main__':
    main()
