"""Print one star's result file in a compact form:  python show.py out/kepler_9726699.json"""
import json, sys
s = json.load(open(sys.argv[1]))
print({k: s.get(k) for k in ('mission', 'id', 'files', 'mb', 'points', 'days', 'cadence_s', 'n_flares', 'rot_period_d', 'mode')})
print('timing', s['timing_s'])
for r in s.get('results', []):
    print(r['cls'], r['win'], 'class', r['n_class'], 'used', r['n_used'])
    for st in r['stats']:
        extra = ' '.join('%s=%s' % (k, v) for k, v in st.items() if k.startswith('tau5'))
        print('   %4.2g-%gh n=%3d step=%7.1f ppm (median %7.1f) noise=%6.1f z=%5.2f slope=%7.1f/dex %s' % (
            st['a'], st['b'], st['n'], st['step_ppm'], st['median_ppm'], st['null_sd_ppm'], st['z'], st['slope_ppm_per_dex'], extra))
    if 'recovery' in r:
        print('   recovery', r['recovery'])
