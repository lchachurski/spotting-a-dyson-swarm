"""Same flares, other reduction: the big flares the search averaged, measured again in the full-frame light
curves (TESS-SPOC files, 200 s or 600 s) of the same sectors. Same photons, different processing."""
import json, os, re, sys, urllib.parse
import numpy as np
sys.path.insert(0, sys.argv[1])
import flarestack as fs, afterglow as ag, vet
cache, out_dir = sys.argv[2], os.path.join(sys.argv[1], 'out_v2')
AFTER = 3.0
TICS = ['176980970', '270491761', '159510452']
req = {'service': 'Mast.Caom.Filtered', 'format': 'json', 'pagesize': 2000, 'page': 1, 'params': {'columns': 'obs_id,target_name,provenance_name,sequence_number,t_exptime,dataURL', 'filters': [
    {'paramName': 'obs_collection', 'values': ['HLSP']}, {'paramName': 'target_name', 'values': TICS},
    {'paramName': 'dataproduct_type', 'values': ['timeseries']}, {'paramName': 'provenance_name', 'values': ['TESS-SPOC']}]}}
rows = json.loads(fs.http_get(fs.MAST + '?' + urllib.parse.urlencode({'request': json.dumps(req)}))).get('data', [])

def reduce(t, f, H, a0, known=None):
    o = np.argsort(t); t, f = t[o], f[o]
    Sd = fs.prepare(t, f, 'tess', known=known); fs.set_bin(Sd['dt'])
    Y, grid = fs.binned(Sd, Sd['f']); fl = Sd['fl']
    nb = lambda h: int(round(h / fs.BW_H))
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
    d = np.array([stat(pk[i], eb[i]) for i in range(len(fl))])
    rng = np.random.default_rng(11)
    dn = np.array([stat(p, p + 4) for p in rng.integers(0, len(Y), 20000)])
    return fl, d, float(np.nanstd(dn)), Sd

for tic in TICS:
    mission, w, H, step_ppm, said, score = vet.flagged(out_dir, tic)
    z = np.load(os.path.join(out_dir, 'tess_%d.npz' % int(tic)))
    a0 = float(np.median(24 * (z[w + '_tend'] - z[w + '_tpeak']))) + ag.SETTLE
    two = {}
    for u in fs.tess_urls(tic):
        m = re.search(r'-s(\d{4})-', str(u))
        if m:
            two[int(m.group(1))] = u[1]
    ffi = {int(r['sequence_number']): (r['dataURL'], r['t_exptime']) for r in rows if str(r['target_name']) == tic and (r['t_exptime'] or 9e9) <= 700 and r.get('dataURL')}
    both = sorted(set(two) & set(ffi))
    print('\nTIC %s: step %d ppm to %.1f h; the search averaged %d flares. 2-minute sectors %s; of these with 200 s or 600 s full-frame curves: %s' % (tic, step_ppm, H, len(z[w + '_tpeak']), sorted(two), both))
    parts = [fs.read_lc(fs.fetch(two[s], cache), 'tess') for s in sorted(two)]            # the search's own reduction: all its sectors
    fa, da, sa, Sa = reduce(np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts]), H, a0)
    mine = np.array([np.any(np.abs(z[w + '_tpeak'] - tp) < 1e-6) for tp in fa[:, 1]])
    print('  2-minute reduction: %d flares found, %d of the search\'s flares recognised, noise of one flare %.0f ppm' % (len(fa), int(mine.sum()), 1e6 * sa))
    v = da[mine & np.isfinite(da)]
    print('  the search\'s flares in 2-minute data: %d usable, mean %+.0f ppm +- %.0f' % (len(v), 1e6 * v.mean() if len(v) else np.nan, 1e6 * sa / np.sqrt(max(1, len(v)))))
    pairs = []
    for cad in sorted({ffi[s][1] for s in both}):
        secs = [s for s in both if ffi[s][1] == cad]
        parts = [fs.read_lc(fs.fetch('https://mast.stsci.edu/api/v0.1/Download/file?uri=' + urllib.parse.quote(ffi[s][0], safe=':/'), cache), 'tess') for s in secs]
        fb, db, sb, Sb = reduce(np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts]), H, a0, known=fa[:, [0, 2]])
        n = 0
        for i in np.where(mine)[0]:
            j = np.argmin(np.abs(fb[:, 1] - fa[i, 1])) if len(fb) else -1
            if j >= 0 and abs(fb[j, 1] - fa[i, 1]) < 20 / 1440:
                n += 1
                pairs.append((fa[i, 1], fa[i, 3], fb[j, 3], da[i], db[j], sb, cad))
        print('  full-frame %4.0f s, sectors %s: %d points, rotation %.3f d (2-minute: %.3f), %d of the search\'s flares fall here, noise of one flare %.0f ppm' % (cad, secs, len(Sb['t']), Sb['P'], Sa['P'], n, 1e6 * sb))
    for tp, h2, hf, d2, dF, sb, cad in pairs:
        print('     day %.2f  height %5.1f%% | %5.1f%%   measure 2-minute %8s | full-frame (%.0f s) %8s' % (tp, 100 * h2, 100 * hf, 'unusable' if not np.isfinite(d2) else '%+.0f' % (1e6 * d2), cad, 'unusable' if not np.isfinite(dF) else '%+.0f' % (1e6 * dF)))
    p = np.array([(d2, dF, sb) for tp, h2, hf, d2, dF, sb, cad in pairs if np.isfinite(d2) and np.isfinite(dF)])
    if len(p):
        print('  %d of the search\'s flares usable in both: 2-minute mean %+.0f ppm +- %.0f | full-frame mean %+.0f ppm +- %.0f | step predicts %+d' % (
            len(p), 1e6 * p[:, 0].mean(), 1e6 * sa / np.sqrt(len(p)), 1e6 * p[:, 1].mean(), 1e6 * np.sqrt((p[:, 2] ** 2).sum()) / len(p), step_ppm))
        if len(p) > 2:
            print('     flare by flare: correlation %.2f, scatter of the difference %.0f ppm' % (np.corrcoef(p[:, 0], p[:, 1])[0, 1], 1e6 * (p[:, 1] - p[:, 0]).std(ddof=1)))
    pf = np.array([(dF, sb) for tp, h2, hf, d2, dF, sb, cad in pairs if np.isfinite(dF)])
    if len(pf):
        print('  all of the search\'s flares usable in full-frame data (%d): mean %+.0f ppm +- %.0f' % (len(pf), 1e6 * pf[:, 0].mean(), 1e6 * np.sqrt((pf[:, 1] ** 2).sum()) / len(pf)))
