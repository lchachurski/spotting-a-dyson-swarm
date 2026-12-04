"""Round 4, point 2: a test for new flares only, with the star and the end fixed now. Statistic for one flare:
D = mean excess at 3 to 7.5 h minus mean excess at 7.5 to 12 h. What the two fitted models of the 14 stacked flares
predict, how noisy one flare is, and how many new flares tell them apart. Saved stack only."""
import os, sys, numpy as np
FS = os.getcwd(); sys.path[:0] = [FS, os.path.join(FS, 'extra')]
import afterglow as ag, flarestack as fs
z, meta, rec = ag.load(os.path.join(FS, 'out_v3', 'tess_176980970.npz'))
row, groups = ag.search(z, meta, rec, ag.star_rng(meta))
full, cfg = groups['long'][0], ag.SETS['long']
t = full.t
amp, ed = z['long_amp'].astype(float), z['long_ed_s'].astype(float)
half = np.clip(ed / (1.8 * amp) / 3600, 0.01, 3.0)
pos, tp = (t > 0), np.maximum(t, 0)
sc, end, tau, det = full.fit(full.b_obs, full.yy)
q, l, h, b4, q3, l3, b3 = det
def curves(qq, tl, b, step_end=None, step=0.0):
    x = tp[None, :] / (qq * half[:, None])
    c1 = amp[:, None] * (0.689 * np.exp(-1.6 * x) + 0.303 * np.exp(-0.2783 * x)) * pos[None, :]
    y = b[0] * c1 + (b[1] * full.S + b[2])[:, None] * (np.exp(-tp / tl) * pos)[None, :]
    if step_end is not None:
        y = y + step * ((t > 0) & (t < step_end))[None, :]
    return y * 1e6
A, B = (t > 3.0) & (t <= 7.5), (t > 7.5) & (t <= 12.0)
D = lambda Y: np.nanmean(Y[..., A], axis=-1) - np.nanmean(Y[..., B], axis=-1)
fade, stepm = D(curves(ag.QS[q3], cfg['tl'][l3], b3)), D(curves(ag.QS[q], cfg['tl'][l], b4[:3], end, b4[3]))
tl = fs.lags(fs.WINDOWS['long']); R = z['long_resid'].astype(float) * 1e6; N = fs.unpack(z['long_null']) * 1e6
A2, B2 = (tl > 3.0) & (tl <= 7.5), (tl > 7.5) & (tl <= 12.0)
D2 = lambda Y: np.array([np.nanmean(y[A2]) - np.nanmean(y[B2]) for y in Y])
dn = D2(N); dn = dn[np.isfinite(dn)]; s1 = float(np.std(dn)); dobs = D2(R)
print('== new flares: TIC 176980970, D = level at 3 to 7.5 h minus level at 7.5 to 12 h, one flare')
print('   the step model predicts %+.0f ppm (flare to flare %.0f to %.0f); the fade %+.0f ppm (%.0f to %.0f); noise of one flare %.0f ppm (from %d flare-free curves, their mean %+.0f)'
      % (stepm.mean(), stepm.min(), stepm.max(), fade.mean(), fade.min(), fade.max(), s1, len(dn), dn.mean()))
print('   the 14 flares that picked the star and the end (not a fair sample): %+.0f +- %.0f ppm' % (dobs.mean(), s1 / np.sqrt(len(dobs))))
gap = stepm.mean() - fade.mean()
for k in (2, 3):
    n = int(np.ceil((k * s1 / gap) ** 2))
    days = n / (14 / 903.0)
    print('   new flares for %d sigma between the two: %d; at 14 such flares per 903 days of data that is %.0f days of data (%.1f years), or %.0f calendar years at the past share of %.0f%%'
          % (k, n, days, days / 365.25, days / 365.25 / (903 / (7.4 * 365.25)), 100 * 903 / (7.4 * 365.25)))
print('   equator-on rotation speed 2 pi R / P: %.1f km/s (R = 0.42 solar radii, P = 14.68 h); flat sheet at 11.2 million km: %.0f K' % (2 * np.pi * 0.42 * 695700 / (14.68 * 3600), 3257 * np.sqrt(0.42 * 695700 / 1.12e7) / 2 ** 0.25))
