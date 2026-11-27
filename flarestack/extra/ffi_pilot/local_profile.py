"""Pilot: hour by hour after the flare, against each flare's own baseline (see local_baseline.py), and how much
the answer depends on the baseline's shape and hours.

    python local_profile.py <flarestack folder> <download folder>
"""
import glob, os, re, sys
import numpy as np
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flarestack as fs, vet
from local_baseline import qlp, cat
cache, out_dir = sys.argv[2], os.path.join(sys.argv[1], 'out_v2')
HOURS = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6)]

def resid(t, f, good, tp, order=2, pre=(-5.0, -0.4), late=(6.5, 10.0)):
    h = 24 * (t - tp)
    base = good & (((h > pre[0]) & (h < pre[1])) | ((h > late[0]) & (h < late[1])))
    if (base & (h < 0)).sum() < 15 or (base & (h > 0)).sum() < 15:
        return None
    c = np.polyfit(h[base], f[base], order)
    m = good & (h > 0) & (h < 6.5)
    return h[m], f[m] - np.polyval(c, h[m])

def profile(name, t, f, good, tps, ends, **kw):
    rows = []
    for tp, te in zip(tps, ends):
        r = resid(t, f, good, tp, **kw)
        if r is None:
            continue
        h, y = r
        a_end = max(1.0, 24 * (te - tp) + 0.35)
        rows.append([np.mean(y[(h >= max(a, a_end)) & (h < b)]) if ((h >= max(a, a_end)) & (h < b)).sum() >= 4 else np.nan for a, b in HOURS])
    R = 1e6 * np.array(rows).reshape(-1, len(HOURS))
    n = np.isfinite(R).sum(axis=0)
    mean, se = np.nanmean(R, axis=0), np.nanstd(R, axis=0, ddof=1) / np.sqrt(np.maximum(n, 1))
    med = np.nanmedian(R, axis=0)
    print('   %-36s %2d flares | mean ' % (name, len(R)) + '  '.join('%+5.0f+-%-4.0f' % (m, s) for m, s in zip(mean, se)) + ' | median ' + ' '.join('%+5.0f' % m for m in med))
    return R

for tic in ('270491761', '159510452'):
    mission, w, H, step_ppm, said, score = vet.flagged(out_dir, tic)
    z = np.load(os.path.join(out_dir, 'tess_%d.npz' % int(tic)))
    ed_min = float(z[w + '_ed_s'].min())
    print('\nTIC %s: step of %+d ppm to %.1f h. Brightness above each flare\'s own baseline, ppm, in hours 1-2, 2-3, 3-4, 4-5, 5-6 after the peak' % (tic, step_ppm, H))
    two = sorted(glob.glob(os.path.join(cache, 'tess*-%016d-*_lc.fits' % int(tic))))
    used = {int(re.search(r'-s(\d{4})-', p).group(1)) for p in two}
    data = {'2-minute': cat([fs.read_lc(p, 'tess') for p in two]),
            'TESS-SPOC new': cat([fs.read_lc(p, 'tess') for p in sorted(glob.glob(os.path.join(cache, 'hlsp_tess-spoc_tess_phot_%016d-s*_lc.fits' % int(tic))))
                                  if int(re.search(r'-s(\d{4})_', p).group(1)) not in used and int(re.search(r'-s(\d{4})_', p).group(1)) >= 27]),
            'QLP raw new': cat([qlp(p) for p in sorted(glob.glob(os.path.join(cache, 'hlsp_qlp_tess_ffi_s*-%016d_tess_v0?_llc.fits' % int(tic))))
                                if int(re.search(r'_s(\d{4})-', p).group(1)) not in used and int(re.search(r'_s(\d{4})-', p).group(1)) >= 27])}
    keep = {}
    for name, (t, f) in data.items():
        S = fs.prepare(t, f, 'tess'); fl = S['fl']; big = fl[:, 4] >= ed_min
        if name == '2-minute':
            profile('2-minute, the search\'s flares', t, f, S['good'], z[w + '_tpeak'], z[w + '_tend'])
            profile('2-minute, smaller flares', t, f, S['good'], fl[~big, 1], fl[~big, 2])
        else:
            profile(name + ', big flares', t, f, S['good'], fl[big, 1], fl[big, 2])
            profile(name + ', smaller flares', t, f, S['good'], fl[~big, 1], fl[~big, 2])
        keep[name] = (t, f, S['good'], (z[w + '_tpeak'], z[w + '_tend']) if name == '2-minute' else (fl[big, 1], fl[big, 2]))
    print('   how the first two hours (1-3 h) depend on the baseline:')
    for label, kw in (('straight line', dict(order=1)), ('parabola (used)', dict(order=2)), ('cubic', dict(order=3)), ('parabola, hours -4..-0.5 and 7..11', dict(order=2, pre=(-4.0, -0.5), late=(7.0, 11.0))),
                      ('parabola, hours -6..-0.4 and 6..9', dict(order=2, pre=(-6.0, -0.4), late=(6.0, 9.0)))):
        out = []
        for name, (t, f, good, (tps, ends)) in keep.items():
            v = []
            for tp, te in zip(tps, ends):
                r = resid(t, f, good, tp, **kw)
                if r is None:
                    continue
                h, y = r; m = (h > max(1.0, 24 * (te - tp) + 0.35)) & (h <= 3)
                if m.sum() >= 8:
                    v.append(1e6 * y[m].mean())
            out.append('%s %+5.0f+-%-4.0f (%d)' % (name, np.mean(v), np.std(v, ddof=1) / np.sqrt(len(v)), len(v)) if len(v) > 1 else '%s none' % name)
        print('      %-38s ' % label + ' | '.join(out))
