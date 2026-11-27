#!/usr/bin/env python3
"""gaia_extra.py: two more Gaia tables per patch, for search5.py. Written 19 November 2026.

    python extra/gaia_extra.py kepler north mid cap2 cap3 cap4 cap5

For every patch (centre and radius from its first log line) and the same range of red magnitudes as the star list:
- hot_<name>.csv: stars that Gaia's module for hot stars (ESP-HS) classes as O, B or A, with its temperature,
  gravity and reddening;
- vari_<name>.csv: stars with an entry in Gaia's summary of variable stars: the range of their G brightness over
  Gaia's own record, and the class Gaia's classifier gives them.
Both go next to the star lists. Asked from the Gaia archive as background jobs, like the star lists.
"""
import os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import patch as P

WHERE = "1=CONTAINS(POINT('ICRS',g.ra,g.dec), CIRCLE('ICRS',%.5f,%.5f,%.4f)) AND g.phot_rp_mean_mag >= %.2f AND g.phot_rp_mean_mag < %.2f"
Q = {'hot': "SELECT g.source_id, a.spectraltype_esphs, a.teff_esphs, a.logg_esphs, a.ebpminrp_esphs, a.flags_esphs FROM gaiadr3.gaia_source AS g "
            "JOIN gaiadr3.astrophysical_parameters AS a ON a.source_id = g.source_id WHERE " + WHERE + " AND a.spectraltype_esphs IN ('O', 'B', 'A')",
     'vari': "SELECT g.source_id, v.range_mag_g_fov, v.trimmed_range_mag_g_fov, v.std_dev_mag_g_fov, v.num_selected_g_fov, c.best_class_name, c.best_class_score "
             "FROM gaiadr3.gaia_source AS g JOIN gaiadr3.vari_summary AS v ON v.source_id = g.source_id "
             "LEFT JOIN gaiadr3.vari_classifier_result AS c ON c.source_id = g.source_id WHERE " + WHERE}


def job(q):
    for attempt in range(3):
        head = P.curl(['-m', '60', '-D', '-', '-o', '/dev/null', P.GAIA, '--data-urlencode', 'REQUEST=doQuery', '--data-urlencode', 'LANG=ADQL', '--data-urlencode', 'FORMAT=csv',
                       '--data-urlencode', 'PHASE=RUN', '--data-urlencode', 'MAXREC=3000000', '--data-urlencode', 'QUERY=' + q])
        loc = [l.split(None, 1)[1].strip() for l in head.splitlines() if l.lower().startswith('location:')][0]
        for _ in range(360):
            ph = P.curl(['-m', '30', loc + '/phase']).strip()
            if ph in ('COMPLETED', 'ERROR', 'ABORTED'):
                break
            time.sleep(5)
        if ph == 'COMPLETED':
            txt = P.curl(['-m', '1800', '-L', loc + '/results/result'])
            if txt.startswith('source_id'):
                return txt
        time.sleep(20)
    raise IOError('Gaia job ended as %s' % ph)


def where(name):
    line = [l for l in open(os.path.join(os.path.dirname(P.CAT.rstrip('/')), 'run_patch.sh')).read().splitlines()] if False else None
    plan = {}
    for f in ('night.txt', 'night2.txt'):
        for l in open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), f)):
            v = l.split('#')[0].split()
            if len(v) == 4:
                plan[v[0]] = tuple(float(x) for x in v[1:])
    return plan[name]


for name in sys.argv[1:]:
    ra, dec, rad = where(name)
    for kind, q in Q.items():
        path = os.path.join(P.CAT, '%s_%s.csv' % (kind, name))
        if os.path.exists(path):
            print('%s %s: already there' % (name, kind), flush=True); continue
        t0 = time.time()
        txt = job(q % (ra, dec, rad, P.RP_RANGE[0], P.RP_RANGE[1]))
        open(path, 'w').write(txt)
        print('%s %s: %d rows in %.0f s' % (name, kind, txt.count('\n') - 1, time.time() - t0), flush=True)
