"""Pilot: which full-frame light curves (QLP, TESS-SPOC) exist at MAST for the flagged stars, and what is in them."""
import json, os, re, sys, urllib.parse
import numpy as np
sys.path.insert(0, sys.argv[1])
import flarestack as fs
from astropy.io import fits

CACHE = sys.argv[2]; os.makedirs(CACHE, exist_ok=True)
TICS = ['176980970', '270491761', '159510452']
req = {'service': 'Mast.Caom.Filtered', 'format': 'json', 'pagesize': 2000, 'page': 1, 'params': {'columns': 'obsid,obs_id,target_name,provenance_name,sequence_number,t_exptime,dataURL', 'filters': [
    {'paramName': 'obs_collection', 'values': ['HLSP']}, {'paramName': 'target_name', 'values': TICS},
    {'paramName': 'dataproduct_type', 'values': ['timeseries']}, {'paramName': 'provenance_name', 'values': ['QLP', 'TESS-SPOC']}]}}
ans = json.loads(fs.http_get(fs.MAST + '?' + urllib.parse.urlencode({'request': json.dumps(req)})))
rows = ans.get('data', [])
print('archive rows:', len(rows))
used = {}
for tic, urls in fs.tess_urls_many(TICS).items():
    used[tic] = sorted({int(m.group(1)) for u in urls for m in [re.search(r'-s(\d{4})-', str(u))] if m})
total = 0
for tic in TICS:
    mine = sorted((r for r in rows if str(r['target_name']) == tic), key=lambda r: (r['sequence_number'], r['provenance_name']))
    print('\nTIC %s  sectors with 2-minute data (used by the search): %s' % (tic, used[tic]))
    for r in mine:
        sec = int(r['sequence_number']); new = sec not in used[tic]
        line = '  sector %3d  %-9s  exposure %5.0f s  %s' % (sec, r['provenance_name'], r['t_exptime'] or 0, 'NEW' if new else 'also in 2-minute data')
        if new and r.get('dataURL'):
            url = 'https://mast.stsci.edu/api/v0.1/Download/file?uri=' + urllib.parse.quote(r['dataURL'], safe=':/')
            path = os.path.join(CACHE, r['dataURL'].rsplit('/', 1)[1])
            if not os.path.exists(path):
                data = fs.http_get(url)
                open(path, 'wb').write(data)
            total += os.path.getsize(path)
            with fits.open(path, memmap=False) as h:
                d = h[1].data; cols = d.columns.names
                t = np.asarray(d['TIME'], float)
                fcol = next(c for c in ('KSPSAP_FLUX', 'PDCSAP_FLUX', 'SAP_FLUX') if c in cols)
                f = np.asarray(d[fcol], float); q = np.asarray(d['QUALITY'])
                ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
                dt = np.median(np.diff(t[ok])) * 1440 if ok.sum() > 2 else np.nan
                fn = f[ok] / np.nanmedian(f[ok]) if ok.sum() else f[ok]
                p2p = 1.4826 * np.median(np.abs(np.diff(fn) - np.median(np.diff(fn)))) / np.sqrt(2) if len(fn) > 3 else np.nan
                line += '  %s: %d good points of %d, every %.1f min, point-to-point scatter %.2f%%, %d kB' % (fcol, ok.sum(), len(t), dt, 100 * p2p, os.path.getsize(path) // 1000)
        print(line)
print('\ndownloaded %.1f MB into %s' % (total / 1e6, CACHE))
