"""Round 5: the paper's comparison of a step with a fade on the stacked curve (18 half-hour points from 3 to 12 h),
run on every testable TESS star. How many real stacks prefer a step as strongly as TIC 176980970? Saved stacks only."""
import os, sys, csv, warnings, numpy as np
from multiprocessing import Pool
warnings.filterwarnings('ignore')
FS = os.getcwd(); sys.path[:0] = [FS, os.path.join(FS, 'extra')]
import afterglow as ag, flarestack as fs
ENDS, HALVES = np.arange(3.5, 12.01, 0.5), np.arange(0.3, 20.01, 0.1)

def one(sid):
    try:
        z, meta, rec = ag.load(os.path.join(FS, 'out_v3', 'tess_%s.npz' % sid))
        t = fs.lags(fs.WINDOWS['long'])
        R, N = z['long_resid'].astype(float), fs.unpack(z['long_null'])
        g = np.floor(np.rint(t / fs.BW_H).astype(int) / 3).astype(int)
        tt, y, e = [], [], []
        for gi in np.unique(g):
            sel = g == gi
            per = np.array([np.nanmean(r[sel]) if np.isfinite(r[sel]).any() else np.nan for r in R])
            pn = np.array([np.nanmean(r[sel]) if np.isfinite(r[sel]).any() else np.nan for r in N])
            tt.append(t[sel].mean() + 0.5 * fs.BW_H); y.append(np.nanmean(per)); e.append(np.nanstd(pn) / np.sqrt(max(np.isfinite(per).sum(), 1)))
        tt, y, e = np.array(tt), 1e6 * np.array(y), 1e6 * np.array(e)
        m = (tt > 3.0) & (tt <= 12.0)
        T, Y, E = tt[m], y[m], e[m]
        if not (np.isfinite(Y).all() and np.isfinite(E).all() and (E > 0).all()):
            return None
        c2 = lambda model: float((((Y - model) / E) ** 2).sum())
        st = (c2(0), 0.0, 0.0)
        for end in ENDS:
            s = (T < end).astype(float); h = (Y * s / E ** 2).sum() / (s / E ** 2).sum()
            if h > 0 and c2(h * s) < st[0]:
                st = (c2(h * s), h, end)
        fd = c2(0)
        for half in HALVES:
            s = 2.0 ** (-(T - 3.0) / half); a = (Y * s / E ** 2).sum() / (s ** 2 / E ** 2).sum()
            if a > 0:
                fd = min(fd, c2(a * s))
        # the flares one by one in the hours of the step: one height for all?
        sel = (t > 3.0) & (t <= st[2]) if st[2] > 3.5 else (t > 3.0) & (t <= 3.5)
        ef = np.array([np.nanmean(r[sel]) if np.isfinite(r[sel]).any() else np.nan for r in R]) * 1e6
        nn = np.array([np.nanmean(r[sel]) for r in N if np.isfinite(r[sel]).mean() > 0.6]) * 1e6
        ok = np.isfinite(ef); s1 = np.std(nn)
        chi1 = float((((ef[ok] - ef[ok].mean()) / s1) ** 2).sum()) if ok.sum() > 2 and s1 > 0 else np.nan
        return dict(id=sid, none=c2(0), step=st[0], h=st[1], end=st[2], fade=fd, n=int(ok.sum()), chi1=chi1)
    except Exception:
        return None

if __name__ == '__main__':
    rows = {r['id']: r for r in csv.DictReader(open('out_v3/stage2.csv')) if r['n_long'] and int(r['n_long']) >= 12}
    with Pool(8) as p:
        res = [r for r in p.map(one, list(rows), chunksize=20) if r]
    me = [r for r in res if r['id'] == '176980970'][0]
    gap = lambda r: r['fade'] - r['step']
    print('== shape, all stars: %d testable TESS stars with a complete stack' % len(res))
    print('   TIC 176980970: nothing %.1f, step %.1f (%.0f ppm until %.1f h), fade %.1f; the step fits better by %.1f; one height for its %d flares: chi-square %.1f'
          % (me['none'], me['step'], me['h'], me['end'], me['fade'], gap(me), me['n'], me['chi1']))
    strong = sorted([r for r in res if gap(r) >= gap(me) - 1e-9], key=lambda r: -gap(r))
    inside = [r for r in strong if r['end'] <= 11.5]
    print('   stars whose stack prefers a step to a fade by as much or more: %d of %d; with the step ending inside the range (11.5 h or earlier): %d' % (len(strong), len(res), len(inside)))
    for r in inside:
        rr = rows[r['id']]
        print('      %-11s step fits better by %5.1f; %5.0f ppm until %4.1f h; search score %5.2f (%s); one height for its %2d flares: chi-square %6.1f'
              % (r['id'], gap(r), r['h'], r['end'], float(rr['z_long']), rr['verdict_long'], r['n'], r['chi1']))
