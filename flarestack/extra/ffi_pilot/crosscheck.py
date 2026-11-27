"""Cross-check of the full-frame pilot: sectors that have both 2-minute and full-frame (200 s) light curves.
The same measure is taken from both, flare by flare."""
import json, os, re, sys, urllib.parse
import numpy as np
sys.path.insert(0, sys.argv[1])
import flarestack as fs, afterglow as ag, vet
cache, out_dir = sys.argv[2], os.path.join(sys.argv[1], 'out_v2')
AFTER = 3.0
TICS = ['270491761', '159510452']
req = {'service': 'Mast.Caom.Filtered', 'format': 'json', 'pagesize': 2000, 'page': 1, 'params': {'columns': 'obs_id,target_name,provenance_name,sequence_number,t_exptime,dataURL', 'filters': [
    {'paramName': 'obs_collection', 'values': ['HLSP']}, {'paramName': 'target_name', 'values': TICS},
    {'paramName': 'dataproduct_type', 'values': ['timeseries']}, {'paramName': 'provenance_name', 'values': ['TESS-SPOC']}]}}
rows = json.loads(fs.http_get(fs.MAST + '?' + urllib.parse.urlencode({'request': json.dumps(req)}))).get('data', [])

def measure(t, f, H, a0, ed_min):
    o = np.argsort(t); t, f = t[o], f[o]
    Sd = fs.prepare(t, f, 'tess'); fs.set_bin(Sd['dt'])
    Y, grid = fs.binned(Sd, Sd['f']); fl = Sd['fl']
    nb = lambda h: int(round(h / fs.BW_H))
    big = np.where(fl[:, 4] >= ed_min)[0]
    pk, eb = fs.to_bins(grid, fl[:, 1]), fs.to_bins(grid, fl[:, 2] + 10 / 1440)
    def stat(p, e):
        if p < 0 or e < 0:
            return np.nan
        i0, i1, i2 = max(p + nb(a0), e + 1), p + nb(H), p + nb(H + AFTER)
        if i2 >= len(Y) or i1 - i0 < 3:
            return np.nan
        A, B = Y[i0:i1 + 1], Y[i1 + 1:i2 + 1]
        if np.isfinite(A).mean() < 0.5 or np.isfinite(B).mean() < 0.5:
            return np.nan
        return float(np.nanmean(A) - np.nanmean(B))
    alone = lambda i: not np.any((fl[big[big != i], 0] > fl[i, 0] - 3 / 24) & (fl[big[big != i], 0] < fl[i, 1] + (H + AFTER) / 24))
    d = np.array([stat(pk[i], eb[i]) if alone(i) else np.nan for i in range(len(fl))])
    rng = np.random.default_rng(11)
    dn = np.array([stat(p, p + 4) for p in rng.integers(0, len(Y), 20000)])
    return fl, d, float(np.nanstd(dn)), Sd

for tic in TICS:
    mission, w, H, step_ppm, said, score = vet.flagged(out_dir, tic)
    z = np.load(os.path.join(out_dir, 'tess_%d.npz' % int(tic)))
    ed_min, a0 = float(z[w + '_ed_s'].min()), float(np.median(24 * (z[w + '_tend'] - z[w + '_tpeak']))) + ag.SETTLE
    two = {}
    for u in fs.tess_urls(tic):
        m = re.search(r'-s(\d{4})-', str(u))
        if m:
            two[int(m.group(1))] = u[1]
    ffi = {int(r['sequence_number']): r['dataURL'] for r in rows if str(r['target_name']) == tic and (r['t_exptime'] or 9e9) <= 250 and r.get('dataURL')}
    both = sorted(set(two) & set(ffi))
    print('\nTIC %s: step %d ppm to %.1f h. Sectors with both 2-minute and 200-second data: %s' % (tic, step_ppm, H, both))
    res = {}
    for kind, urls in (('2-minute', [two[s] for s in both]), ('full-frame', ['https://mast.stsci.edu/api/v0.1/Download/file?uri=' + urllib.parse.quote(ffi[s], safe=':/') for s in both])):
        parts = [fs.read_lc(fs.fetch(u, cache), 'tess') for u in urls]
        t, f = np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])
        fl, d, s1, Sd = measure(t, f, H, a0, ed_min)
        res[kind] = (fl, d, s1)
        big = fl[:, 4] >= ed_min
        v = d[big & np.isfinite(d)]
        print('  %-10s %6d points, rotation %.3f d, %3d flares found, %2d big, %2d of them usable: mean %+6.0f ppm +- %4.0f (noise of one flare %4.0f ppm)' % (
            kind, len(t), Sd['P'], len(fl), int(big.sum()), len(v), 1e6 * v.mean() if len(v) else np.nan, 1e6 * s1 / np.sqrt(max(1, len(v))), 1e6 * s1))
    fa, da, sa = res['2-minute']; fb, db, sb = res['full-frame']
    print('  big flares of the 2-minute data, and the same flare in the full-frame data:')
    pairs = []
    for i in np.where(fa[:, 4] >= ed_min)[0]:
        j = np.argmin(np.abs(fb[:, 1] - fa[i, 1])) if len(fb) else -1
        hit = j >= 0 and abs(fb[j, 1] - fa[i, 1]) < 20 / 1440
        print('     day %.2f  2-minute: height %5.1f%%, energy %4.0f s, measure %8s | full-frame: %s' % (
            fa[i, 1], 100 * fa[i, 3], fa[i, 4], 'unusable' if not np.isfinite(da[i]) else '%+.0f' % (1e6 * da[i]),
            'not found' if not hit else 'height %5.1f%%, energy %4.0f s, measure %8s' % (100 * fb[j, 3], fb[j, 4], 'unusable' if not np.isfinite(db[j]) else '%+.0f' % (1e6 * db[j]))))
        if hit and np.isfinite(da[i]) and np.isfinite(db[j]):
            pairs.append((da[i], db[j]))
    if pairs:
        p = 1e6 * np.array(pairs)
        print('  %d flares measured in both: mean difference full-frame minus 2-minute %+.0f ppm, scatter of the difference %.0f ppm; expected from the two noise levels %.0f ppm' % (
            len(p), (p[:, 1] - p[:, 0]).mean(), (p[:, 1] - p[:, 0]).std(ddof=1) if len(p) > 1 else np.nan, 1e6 * np.hypot(sa, sb)))
