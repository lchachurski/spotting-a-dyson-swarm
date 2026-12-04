"""Round 1, point 5: KIC 6219880 flare by flare in the hours of its step: one height for all flares, or a height that grows with flare energy?"""
import os, sys, numpy as np
FS = os.getcwd(); sys.path[:0] = [FS, os.path.join(FS, 'extra')]
import flarestack as fs, review_checks as rc
rng = np.random.default_rng(5)
for mission, d, sid, a, b in (('kepler', 'out_kepler', '6219880', 1.0, 5.2), ('kepler', 'out_kepler', '6219880', 5.2, 8.6), ('tess', 'out_v3', '176980970', 3.0, 7.5)):
    z, meta, rec = rc.load(mission, d, sid)
    t = fs.lags(fs.WINDOWS['long'])
    R, N = z['long_resid'].astype(float), fs.unpack(z['long_null'])
    ed = z['long_ed_s'].astype(float)
    sel = (t > a) & (t <= b)
    e = np.array([np.nanmean(x[sel]) if np.isfinite(x[sel]).any() else np.nan for x in R]) * 1e6
    nn = np.array([np.nanmean(x[sel]) for x in N if np.isfinite(x[sel]).mean() > 0.6]) * 1e6
    s1 = np.std(nn); m = np.isfinite(e); e, x = e[m], ed[m]
    def chi(shape):
        amp = max(0.0, (e * shape).sum() / (shape ** 2).sum())
        return float((((e - amp * shape) / s1) ** 2).sum()), amp
    c0 = float(((e / s1) ** 2).sum())
    cc, hc = chi(np.ones(len(e))); c75, _ = chi(x ** 0.75); c1, _ = chi(x.astype(float))
    print('== %s %s, %.1f to %.1f h: %d flares, energies %d to %d s; noise of one flare %.0f ppm' % (mission, sid, a, b, len(e), x.min(), x.max(), s1))
    print('   chi-square: nothing %.1f; one height for all (%.0f ppm) %.1f; height growing as energy^0.75 %.1f; as energy %.1f' % (c0, hc, cc, c75, c1))
    # if the height truly grew with energy, how often would "one height" fit this much better (or more)?
    for name, shape, cobs in (('energy^0.75', x ** 0.75, c75), ('energy', x.astype(float), c1)):
        amp = (e * shape).sum() / (shape ** 2).sum(); n = 0
        for _ in range(4000):
            y = amp * shape + rng.normal(0, s1, len(e))
            a1 = max(0.0, (y * shape).sum() / (shape ** 2).sum())
            n += (((y - a1 * shape) ** 2).sum() - ((y - y.mean()) ** 2).sum()) / s1 ** 2 >= cobs - cc
        print('   if the height truly grew as %s: one height fits better by %.1f or more in %d of 4000 tries (%.1f%%)' % (name, cobs - cc, n, n / 40))
    # and the other way round: if one height were the truth, how often would growth with energy fit this much better
    n = 0
    for _ in range(4000):
        y = hc + rng.normal(0, s1, len(e)); sh = x ** 0.75
        a1 = max(0.0, (y * sh).sum() / (sh ** 2).sum())
        n += (((y - y.mean()) ** 2).sum() - ((y - a1 * sh) ** 2).sum()) / s1 ** 2 >= cc - c75
    print('   if one height were the truth: energy^0.75 fits better by %.1f or more in %d of 4000 tries (%.1f%%)' % (cc - c75, n, n / 40))
