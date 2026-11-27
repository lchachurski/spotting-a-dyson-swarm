"""Look by eye: new big flares of a flagged star in the two processings of the same full-frame images.

    python look.py <flarestack folder> <download folder> <picture.png> [TIC] [day,day,...]
"""
import glob, os, re, sys
import numpy as np
sys.path.insert(0, sys.argv[1])
import flarestack as fs
from astropy.io import fits
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
cache, tic = sys.argv[2], int(sys.argv[4]) if len(sys.argv) > 4 else 270491761
def qlp(path, col):
    with fits.open(path, memmap=False) as h:
        d = h[1].data
        t, f, q = np.asarray(d['TIME'], float), np.asarray(d[col], float), np.asarray(d['QUALITY'])
    ok = np.isfinite(t) & np.isfinite(f) & (q == 0)
    return t[ok], f[ok] / np.median(f[ok])
def cat(parts):
    t, f = np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts]); o = np.argsort(t)
    return t[o], f[o]
new = lambda p, rx: int(re.search(rx, p).group(1)) >= 56            # the 200-second sectors
series = {
    'TESS-SPOC': cat([fs.read_lc(p, 'tess') for p in sorted(glob.glob(os.path.join(cache, 'hlsp_tess-spoc_tess_phot_%016d-s*_lc.fits' % tic))) if new(p, r'-s(\d{4})_')]),
    'QLP raw': cat([qlp(p, 'SAP_FLUX') for p in sorted(glob.glob(os.path.join(cache, 'hlsp_qlp_tess_ffi_s*-%016d_tess_v0?_llc.fits' % tic))) if new(p, r'_s(\d{4})-')]),
    'QLP filtered': cat([qlp(p, 'DET_FLUX') for p in sorted(glob.glob(os.path.join(cache, 'hlsp_qlp_tess_ffi_s*-%016d_tess_v0?_llc.fits' % tic))) if new(p, r'_s(\d{4})-')]),
}
days = [float(x) for x in sys.argv[5].split(',')] if len(sys.argv) > 5 else [3324.86, 3363.21, 3495.60, 3502.59]
colors = {'TESS-SPOC': '#2a6fb0', 'QLP raw': '#c8572a', 'QLP filtered': '#3c8f5a'}
fig, axes = plt.subplots(len(days), 1, figsize=(9.5, 2.6 * len(days) + 0.4), sharex=True)
for ax, tp in zip(np.atleast_1d(axes), days):
    for k, (name, (t, f)) in enumerate(series.items()):
        m = (t > tp - 0.2) & (t < tp + 0.42)
        if m.sum() < 10:
            ax.text(0.99, 0.9 - 0.12 * k, name + ': no data here', transform=ax.transAxes, ha='right', fontsize=8, color=colors[name]); continue
        h, y = 24 * (t[m] - tp), f[m]
        base = np.median(y[h > 6.5]) if (h > 6.5).sum() > 5 else np.median(y)
        y = 100 * (y / base - 1)
        ax.plot(h, y, '.', ms=2, color=colors[name], alpha=0.35)
        b = np.floor(h * 3).astype(int)                      # 20-minute medians
        hb = np.array([h[b == i].mean() for i in np.unique(b)]); yb = np.array([np.median(y[b == i]) for i in np.unique(b)])
        ax.plot(hb, yb, '-', lw=1.6, color=colors[name], label=name)
        print('day %.2f %-12s points %3d; mean 1.5-3 h: %+.2f%%, mean 3-6 h: %+.2f%% (relative to hours 6.5-10)' % (tp, name, m.sum(), y[(h > 1.5) & (h < 3)].mean() if ((h > 1.5) & (h < 3)).sum() else np.nan, y[(h > 3) & (h < 6)].mean() if ((h > 3) & (h < 6)).sum() else np.nan))
    ax.axvspan(1.0, 3.0, color='0.85', zorder=0); ax.axhline(0, color='0.6', lw=0.6)
    ax.set_ylim(-1.5, 2.5); ax.set_ylabel('% vs hours 6.5 to 10'); ax.set_title('flare at day %.2f' % tp, fontsize=9, loc='left')
np.atleast_1d(axes)[0].legend(fontsize=8, ncol=3, loc='upper right'); np.atleast_1d(axes)[-1].set_xlabel('hours after the flare peak (grey: the flagged hours; flare peaks are off the scale)')
fig.tight_layout(); fig.savefig(sys.argv[3], dpi=75); print('saved', sys.argv[3])
