#!/usr/bin/env python3
"""infrared_colours.py: are a star's infrared colours those of ordinary stars of its kind, or is there extra heat glow?

    python extra/infrared_colours.py --source 5266642318884581632 --share 0.0015 --teff 3257

The star and its comparison stars come from one table, the Gaia Catalogue of Nearby Stars (stars within about
100 parsecs; ESA Gaia archive, public), which carries each star's WISE brightness at 3.4, 4.6, 12 and 22
micrometres and its 2MASS K. Comparison stars: the same Gaia colour (BP-RP within 0.05), the same absolute
brightness (within 0.75 magnitudes), a well-behaved Gaia solution (RUWE below 1.4) and a 12-micrometre
measurement at least as good as 0.06 magnitudes. The star's colours K-W1, W1-W2 and W1-W3 are compared with
theirs: how far from the middle, in units of the spread, and where in the ranking.

With --share and --teff it also prints what a swarm would add: panels that take that share of the star's output
and give it back as heat at 1000, 600 or 300 K (ideal glowing bodies).

Written on 19 November 2026 for idea 1, test 10.
"""
import argparse, csv, io, math, os, subprocess, sys
import numpy as np

TAP = 'https://gea.esac.esa.int/tap-server/tap/sync'
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLS = ('source_id, parallax, phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, ruwe, k_m_2mass, w1mpro_pm_wise, w1sigmpro_pm_wise, '
        'w2mpro_pm_wise, w2sigmpro_pm_wise, w3mpro_wise, w3sigmpro_wise, w4mpro_wise, w4sigmpro_wise')


def ask(query, path):
    if not os.path.exists(path):
        r = subprocess.run(['curl', '-s', '-m', '300', '--max-filesize', '50000000', TAP, '--data-urlencode', 'REQUEST=doQuery', '--data-urlencode', 'LANG=ADQL',
                            '--data-urlencode', 'FORMAT=csv', '--data-urlencode', 'QUERY=' + query, '-o', path + '.part'], capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit('the archive did not answer (curl exit %d)' % r.returncode)
        os.replace(path + '.part', path)
    text = open(path, encoding='utf-8', errors='replace').read()
    if not text.startswith('source_id'):
        sys.exit('the archive answered with something that is not a table: %s' % text[:200].replace('\n', ' '))
    return list(csv.DictReader(io.StringIO(text)))


def col(rows, key):
    out = []
    for r in rows:
        try:
            out.append(float(r[key]))
        except (TypeError, ValueError):
            out.append(float('nan'))
    return np.array(out)


def planck(lam, T):
    return 1.0 / (lam**5 * math.expm1(14387.77 / (lam * T)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--source', required=True, help='Gaia DR3 source id'); ap.add_argument('--share', type=float); ap.add_argument('--teff', type=float)
    a = ap.parse_args()
    d = os.path.join(HERE, 'data_ir', 'gaia_%s' % a.source); os.makedirs(d, exist_ok=True)
    me = ask('SELECT %s FROM external.gaiaedr3_gcns_main_1 WHERE source_id = %s' % (COLS, a.source), os.path.join(d, 'star.csv'))
    if not me:
        sys.exit('the star is not in the Gaia Catalogue of Nearby Stars')
    s = {k: col(me, k)[0] for k in me[0]}
    bprp = s['phot_bp_mean_mag'] - s['phot_rp_mean_mag']; absg = s['phot_g_mean_mag'] + 5 * math.log10(s['parallax'] / 100)
    rows = ask('SELECT %s FROM external.gaiaedr3_gcns_main_1 WHERE phot_bp_mean_mag - phot_rp_mean_mag BETWEEN %.3f AND %.3f AND w3sigmpro_wise < 0.06 AND ruwe < 1.4'
               % (COLS, bprp - 0.05, bprp + 0.05), os.path.join(d, 'comparison.csv'))
    c = {k: col(rows, k) for k in rows[0]}
    ag = c['phot_g_mean_mag'] + 5 * np.log10(c['parallax'] / 100)
    keep = (abs(ag - absg) < 0.75) & (c['source_id'] != s['source_id']) & np.isfinite(c['w1mpro_pm_wise']) & np.isfinite(c['w3mpro_wise']) & np.isfinite(c['k_m_2mass'])
    print('the star: BP-RP %.3f, absolute G %.2f, parallax %.2f mas, RUWE %.2f; W1 %.3f, W2 %.3f, W3 %.3f +- %.3f, W4 %.3f +- %s' % (
        bprp, absg, s['parallax'], s['ruwe'], s['w1mpro_pm_wise'], s['w2mpro_pm_wise'], s['w3mpro_wise'], s['w3sigmpro_wise'], s['w4mpro_wise'], me[0]['w4sigmpro_wise'] or 'none (upper limit)'))
    print('comparison stars: %d of %d with the same colour pass the cuts' % (keep.sum(), len(rows)))
    for name, mine, theirs, err in (('K-W1', s['k_m_2mass'] - s['w1mpro_pm_wise'], c['k_m_2mass'] - c['w1mpro_pm_wise'], None),
                                    ('W1-W2', s['w1mpro_pm_wise'] - s['w2mpro_pm_wise'], c['w1mpro_pm_wise'] - c['w2mpro_pm_wise'], None),
                                    ('W1-W3', s['w1mpro_pm_wise'] - s['w3mpro_wise'], c['w1mpro_pm_wise'] - c['w3mpro_wise'], s['w3sigmpro_wise'])):
        t = theirs[keep & np.isfinite(theirs)]
        mid = np.median(t); sd = 1.4826 * np.median(abs(t - mid)); lo, hi = np.percentile(t, [16, 84])
        print('   %-5s the star %+.3f; comparison middle %+.3f, spread %.3f (16th to 84th percentile %+.3f to %+.3f); the star is %+.3f from the middle = %+.1f spreads, redder than %.0f%% of them%s' % (
            name, mine, mid, sd, lo, hi, mine - mid, (mine - mid) / sd, 100 * (t < mine).mean(), '' if err is None else '; its own 12 um error %.3f' % err))
        if name == 'W1-W3':
            print('         in light: the star has %+.1f%% at 12 um against the middle of its kind; the spread is %.1f%%' % (100 * (10**(0.4 * (mine - mid)) - 1), 100 * (10**(0.4 * sd) - 1)))
            base = (mine - mid, sd)
    if a.share and a.teff:
        print('what a swarm that takes %.2f%% of the star\'s output would add (star %.0f K):' % (100 * a.share, a.teff))
        for Tp in (1000.0, 600.0, 300.0):
            add = [a.share * (a.teff / Tp)**4 * planck(l, Tp) / planck(l, a.teff) for l in (3.4, 4.6, 12.0, 22.0)]
            print('   panels at %4.0f K: +%.1f%% at 3.4 um, +%.1f%% at 4.6 um, +%.1f%% at 12 um (%.3f mag = %.1f spreads above the middle; the star sits %.1f spreads below that), +%.0f%% at 22 um' % (
                Tp, 100 * add[0], 100 * add[1], 100 * add[2], 2.5 * math.log10(1 + add[2]), 2.5 * math.log10(1 + add[2]) / base[1], (2.5 * math.log10(1 + add[2]) - base[0]) / base[1], 100 * add[3]))


if __name__ == '__main__':
    main()
