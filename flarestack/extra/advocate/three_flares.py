"""Round 3, point 3. Three big flares of TIC 176980970 that the search did not use show 2840 +- 900 ppm by the measure of
extra/skipped_flares.py (test 03): mean from the flares' end to the step's end, minus the mean of the 3 hours after it.
What do the two fitted models of the 14 stacked flares predict for that measure? Saved stack only (the three flares
themselves need the light curves again)."""
import os, sys, numpy as np
FS = os.getcwd(); sys.path[:0] = [FS, os.path.join(FS, 'extra')]
import afterglow as ag
z, meta, rec = ag.load(os.path.join(FS, 'out_v3', 'tess_176980970.npz'))
row, groups = ag.search(z, meta, rec, ag.star_rng(meta))
full, cfg = groups['long'][0], ag.SETS['long']
t = full.t
amp, ed = z['long_amp'].astype(float), z['long_ed_s'].astype(float)
half = np.clip(ed / (1.8 * amp) / 3600, 0.01, 3.0)
pos, tp = (t > 0), np.maximum(t, 0)
sc, end, tau, det = full.fit(full.b_obs, full.yy)
q, l, h, b4, q3, l3, b3 = det
def curve(qq, tl, b, step_end=None, step=0.0):
    x = tp[None, :] / (qq * half[:, None])
    c1 = amp[:, None] * (0.689 * np.exp(-1.6 * x) + 0.303 * np.exp(-0.2783 * x)) * pos[None, :]
    e = np.exp(-tp / tl) * pos
    y = b[0] * c1 + (b[1] * full.S + b[2])[:, None] * e[None, :]
    if step_end is not None:
        y = y + step * ((t > 0) & (t < step_end))[None, :]
    return y.mean(0) * 1e6
fade = curve(ag.QS[q3], cfg['tl'][l3], b3)
stepm = curve(ag.QS[q], cfg['tl'][l], b4[:3], end, b4[3])
dur = 24 * (z['long_tend'] - z['long_tstart'])
a0 = float(np.median(dur)) + ag.SETTLE
print('== three flares: TIC 176980970, the measure of skipped_flares.py on the two fitted models (step until %.1f h; flares last %.2f h in the middle, settle %.1f h)' % (end, np.median(dur), ag.SETTLE))
print('   fade-only fit: flare shape x %.3f, tail with energy %.0f ppm, common tail %.0f ppm, time constant %.1f h; step fit: step %.0f ppm, common tail %.0f ppm, time constant %.1f h'
      % (b3[0], 1e6 * b3[1], 1e6 * b3[2], cfg['tl'][l3], 1e6 * b4[3], 1e6 * b4[2], cfg['tl'][l]))
for start in (a0, 1.0, 1.5, 2.0):
    A = (t >= start) & (t <= end); B = (t > end) & (t <= end + 3.0)
    mf, ms = fade[A].mean() - fade[B].mean(), stepm[A].mean() - stepm[B].mean()
    print('   measured from %.2f h: the fade predicts %+5.0f ppm, the step model %+5.0f ppm. Three unused flares 2840 +- 900: %.1f and %.1f sigma above. The 14 stacked flares 1840 +- 420: %.1f and %.1f sigma above'
          % (start, mf, ms, (2840 - mf) / 900, (2840 - ms) / 900, (1840 - mf) / 420, (1840 - ms) / 420))
