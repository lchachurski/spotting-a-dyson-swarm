"""Round 1: TIC 176980970, the average of the 14 flares hour by hour and in half hours, and the two halves of the record;
KIC 6219880 flare by flare. Saved stacks only."""
import os, sys, numpy as np
FS = os.getcwd(); sys.path[:0] = [FS, os.path.join(FS, 'extra')]
import flarestack as fs, review_checks as rc
z, meta, rec = rc.load('tess', 'out_v3', '176980970')
t = fs.lags(fs.WINDOWS['long']); R = z['long_resid'].astype(float) * 1e6; N = fs.unpack(z['long_null']) * 1e6
m = np.nanmean(R, axis=0)
one = lambda a, b: float(np.nanstd([np.nanmean(x[(t >= a) & (t < b)]) for x in N]))
print('== TIC 176980970: average of the 14 flares (ppm)')
print('   hour by hour: ' + ', '.join('%d-%d: %+5.0f' % (a, a + 1, np.nanmean(m[(t >= a) & (t < a + 1)])) for a in range(3, 12)) + '   (one hour: +- %.0f)' % (one(4, 5) / np.sqrt(len(R))))
print('   half hours:   ' + ', '.join('%.1f: %+5.0f' % (a, np.nanmean(m[(t >= a) & (t < a + 0.5)])) for a in np.arange(3, 9.01, 0.5)) + '   (one half hour: +- %.0f)' % (one(4, 4.5) / np.sqrt(len(R))))
e = np.array([np.nanmean(x[(t > 3.0) & (t <= 7.5)]) for x in R]); s1 = one(3.0, 7.5)
late = z['long_tpeak'] >= np.median(z['long_tpeak'])
print('   3 to 7.5 h, earlier %d flares: %+.0f +- %.0f; later %d flares: %+.0f +- %.0f; difference %.1f sigma' % ((~late).sum(), e[~late].mean(), s1 / np.sqrt((~late).sum()), late.sum(), e[late].mean(), s1 / np.sqrt(late.sum()),
      (e[late].mean() - e[~late].mean()) / (s1 * np.sqrt(1 / late.sum() + 1 / (~late).sum()))))
z, meta, rec = rc.load('kepler', 'out_kepler', '6219880')
t = fs.lags(fs.WINDOWS['long']); R, N = z['long_resid'].astype(float), fs.unpack(z['long_null'])
ed, amp, dur = z['long_ed_s'].astype(float), z['long_amp'].astype(float), 24 * (z['long_tend'] - z['long_tstart'])
lev = lambda X, a, b: np.array([np.nanmean(x[(t > a) & (t <= b)]) for x in X]) * 1e6
e1, e2 = lev(R, 1.0, 5.2), lev(R, 5.2, 8.6); o = np.argsort(ed)
print('== KIC 6219880 flare by flare (sorted by energy): energy s, height ppm, excess 1.0-5.2 h, excess 5.2-8.6 h')
for i in o:
    print('   %5.1f  %6.0f   %+6.0f   %+6.0f' % (ed[i], amp[i] * 1e6, e1[i], e2[i]))
for k, name in zip(np.array_split(o, 3), ('smallest five', 'middle five', 'largest five')):
    print('   %-14s energies %4.1f to %4.1f s: 1.0-5.2 h %+5.0f +- %2.0f; 5.2-8.6 h %+5.0f +- %2.0f' % (name, ed[k].min(), ed[k].max(), e1[k].mean(), 153 / np.sqrt(len(k)), e2[k].mean(), 133 / np.sqrt(len(k))))
s1 = 153.0
def gap(e, x):
    sh = x ** 0.75; a = max(0.0, (e * sh).sum() / (sh ** 2).sum())
    return (((e - a * sh) / s1) ** 2).sum() - (((e - e.mean()) / s1) ** 2).sum()
g = [gap(np.delete(e1, i), np.delete(ed, i)) for i in range(len(ed))]
print('   1.0-5.2 h: "one height" fits better than "grows as energy^0.75" by %.1f with all 15 flares; with one flare left out by %.1f to %.1f (lowest when the largest flare is left out)' % (gap(e1, ed), min(g), max(g)))
