"""Numbers before any wider run: for the catalogue stars that have curves, how many sectors of full-frame
light curves (TESS-SPOC files at MAST) exist that the 2-minute search never used?

    python count_sectors.py <flarestack folder>          # writes ffi_sector_counts.csv next to this script

Only the archive's catalogue is asked (about 150 small questions); no light curve is downloaded.
"""
import csv, json, os, re, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, sys.argv[1])
import flarestack as fs
here = os.path.dirname(os.path.abspath(__file__))
rows = [r for r in csv.DictReader(open(os.path.join(sys.argv[1], 'out_v2', 'summary.csv'))) if r['n_short'] or r['n_long']]
ids = [r['id'] for r in rows]

def ask(block):
    two = {k: {int(m.group(1)) for u in v for m in [re.search(r'-s(\d{4})-', str(u))] if m} for k, v in fs.tess_urls_many(block).items()}
    ffi = {k: {} for k in block}
    page, pages = 1, 1
    while page <= pages:
        req = {'service': 'Mast.Caom.Filtered', 'format': 'json', 'pagesize': 5000, 'page': page, 'params': {'columns': 'target_name,sequence_number,t_exptime', 'filters': [
            {'paramName': 'obs_collection', 'values': ['HLSP']}, {'paramName': 'target_name', 'values': block},
            {'paramName': 'dataproduct_type', 'values': ['timeseries']}, {'paramName': 'provenance_name', 'values': ['TESS-SPOC']}]}}
        ans = json.loads(fs.http_get(fs.MAST + '?' + urllib.parse.urlencode({'request': json.dumps(req)})))
        pages = int(ans.get('paging', {}).get('pagesFiltered', 1) or 1)
        for r in ans.get('data', []):
            k = str(r['target_name'])
            if k in ffi and r.get('sequence_number') is not None:
                ffi[k][int(r['sequence_number'])] = float(r['t_exptime'] or 0)
        page += 1
    return [(k, two.get(k, set()), ffi[k]) for k in block]

blocks = [ids[i:i + 40] for i in range(0, len(ids), 40)]
with ThreadPoolExecutor(4) as ex:
    res = [x for part in ex.map(ask, blocks) for x in part]
by = {r['id']: r for r in rows}
out = []
for k, two, ffi in res:
    new = {s: e for s, e in ffi.items() if s not in two}
    out.append(dict(id=k, sectors_2min=len(two), sectors_ffi=len(ffi), new_200s=sum(1 for e in new.values() if e < 300), new_600s=sum(1 for e in new.values() if 300 <= e < 1000),
                    new_1800s=sum(1 for e in new.values() if e >= 1000), n_short=by[k]['n_short'], n_long=by[k]['n_long'], n_flares=by[k]['n_flares'], days=by[k]['days']))
with open(os.path.join(here, 'ffi_sector_counts.csv'), 'w', newline='') as fh:
    w = csv.DictWriter(fh, list(out[0])); w.writeheader(); w.writerows(out)
a = lambda key: np.array([float(o[key] or 0) for o in out])
n2, nf, n200, n600, n1800 = a('sectors_2min'), a('sectors_ffi'), a('new_200s'), a('new_600s'), a('new_1800s')
print('%d stars with curves asked about' % len(out))
print('stars with any full-frame light curve (TESS-SPOC): %d' % int((nf > 0).sum()))
print('2-minute sectors in all: %d (median %d per star)' % (n2.sum(), np.median(n2)))
print('full-frame sectors the search never used: %d at 200 s, %d at 10 min, %d at 30 min' % (n200.sum(), n600.sum(), n1800.sum()))
for name, v in (('200 s', n200), ('200 s or 10 min', n200 + n600)):
    print('  %-16s stars gaining at least 1 sector: %d; at least 3: %d; at least 6: %d; median gain among them %d' % (name, (v >= 1).sum(), (v >= 3).sum(), (v >= 6).sum(), np.median(v[v >= 1]) if (v >= 1).any() else 0))
ns = a('n_short'); gain = (n2 + n200 + n600) / np.maximum(n2, 1)
print('usable big flares per star now (short window): %d stars with 12 or more, %d with 8 to 11, %d with 4 to 7' % ((ns >= 12).sum(), ((ns >= 8) & (ns < 12)).sum(), ((ns >= 4) & (ns < 8)).sum()))
print('if big flares come at the same rate in the new sectors (200 s and 10 min): %d stars would reach 12 or more (now %d); with 200 s only: %d' % (
    (ns * gain >= 12).sum(), (ns >= 12).sum(), (ns * (n2 + n200) / np.maximum(n2, 1) >= 12).sum()))
print('stars now with 12 or more that would at least double their big flares: %d (200 s and 10 min), %d (200 s only)' % (((ns >= 12) & (gain >= 2)).sum(), ((ns >= 12) & ((n2 + n200) / np.maximum(n2, 1) >= 2)).sum()))
print('download for all unused sectors: about %.1f GB at 200 s (1.2 MB each), %.1f GB at 10 min (0.45 MB each), %.2f GB at 30 min (0.15 MB each)' % (n200.sum() * 1.2e-3, n600.sum() * 0.45e-3, n1800.sum() * 0.15e-3))
