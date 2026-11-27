#!/usr/bin/env python3
"""Stage 3 of the flare-reflex test: a second look at one star that the search flagged.

    python vet.py out_v2 --id 270491761      # numbers and a picture; downloads about 2 MB per TESS sector

The search (afterglow.py) only ever sees a star's biggest flares. This downloads the star again and asks
what the search could not: is the same extra light there after the star's smaller flares?
  - If it is, the step follows every flare, whatever its size. No afterglow does that.
  - If it is not, nothing is settled. An afterglow shrinks with the flare, and a reflex is expected to do
    nothing below some danger level, so both leave the smaller flares without a step. Telling those two
    apart takes many big flares: a reflex keeps one height among them, an afterglow keeps growing.

The star's flares are put in three groups by energy: the ones the search used, and the rest in two halves.
For every flare it measures the brightness inside the flagged step (from when the flares have ended until the
step's end) minus the brightness in the three hours after it. Then:
  1. a fake step of the flagged size is added after every flare and everything is measured again. The change
     in the smaller flares' number is what a real step would put there, at the least;
  2. the smaller flares' real number is compared with that, and with what an afterglow that grows in
     proportion to flare energy would give.
"""
import argparse, csv, json, os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import flarestack as fs
import afterglow as ag

AFTER_H = 3.0          # hours after the step's end that the step is compared with
SHORT_BY = 2.0         # the smaller flares must fall this many sigma short of the flagged step to count against it


def flagged(out_dir, ident, window=None):
    """The star's line in stage2.csv: which window set flagged it, when the step ends and how big it is."""
    rows = [r for r in csv.DictReader(open(os.path.join(out_dir, 'stage2.csv'))) if int(r['id']) == int(ident)]
    if not rows:
        sys.exit('star %s is not in %s/stage2.csv' % (ident, out_dir))
    r = rows[0]
    if window is None:
        cand = [w for w in ag.SETS if r.get('verdict_' + w) == 'candidate']
        window = cand[0] if cand else max(ag.SETS, key=lambda w: float(r.get('z_' + w) or -9))
    return r['mission'], window, float(r['end_%s_h' % window]), float(r['step_%s_ppm' % window]), r.get('verdict_' + window), float(r['z_' + window])


def download_all(mission, ident, cache, keep, cadence='short', ffi=False):
    """The star's light curve as stage 1 saw it. ffi: also its 200-second full-frame sectors without 2-minute data.
    Returns time, brightness, number of files, MB, and each point's own sampling interval (None without full-frame data)."""
    os.makedirs(cache, exist_ok=True)
    urls = fs.tess_urls(ident) if mission == 'tess' else fs.kepler_urls(ident, cadence)
    extra = []
    if ffi and mission == 'tess':
        have = {u[0] for u in urls}
        extra = [u for u in fs.tess_ffi_urls_many([ident])[str(int(ident))] if u[0] not in have]
    with ThreadPoolExecutor(8) as ex:
        paths = list(ex.map(lambda u: fs.fetch(u[1], cache), list(urls) + extra))
    parts = [fs.read_lc(p, mission) for p in paths]
    mb = sum(os.path.getsize(p) for p in paths) / 1e6
    if not keep:
        for p in paths:
            os.remove(p)
    t, f = np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])
    rate = np.concatenate([np.full(len(p[0]), float(np.median(np.diff(p[0])))) for p in parts]) if extra else None
    o = np.argsort(t)
    return t[o], f[o], len(paths), mb, (rate[o] if rate is not None else None)


def download(mission, ident, cache, keep, cadence='short'):
    return download_all(mission, ident, cache, keep, cadence)[:4]


def measure(S, f, W, H, a0, big, groups, rng):
    """For each group of flares: every usable flare's energy and its brightness inside the step minus the hours
    after it. Also the noise of those numbers, from the same recipe applied at random moments."""
    Y, grid = fs.binned(S, f)
    fl, order, lag = S['fl'], fs.OPTS['order_' + S['mode']], fs.lags(W)
    pk, sb, eb = fs.to_bins(grid, fl[:, 1]), fs.to_bins(grid, fl[:, 0]), fs.to_bins(grid, fl[:, 2] + 10 / 1440)
    lo, hi = (W['pre'] + 3) / 24, W['post'] / 24

    def numbers(R):
        out = []
        for a, b in ((a0, H), (H, min(H + AFTER_H, W['wmax']))):
            sel = (lag > a) & (lag <= b)
            m = np.nanmean(R[:, sel], axis=1)
            m[np.isfinite(R[:, sel]).mean(axis=1) < 0.4] = np.nan
            out.append(m)
        return out[0], out[1], out[0] - out[1]

    res = []
    for name, g in groups:
        g = np.sort(g)
        # as in the search: no big flare from 3 h before the baseline hours to the end of the window
        clear = np.array([not np.any((fl[big[big != i], 0] > fl[i, 0] - lo) & (fl[big[big != i], 0] < fl[i, 2] + hi)) for i in g], bool)
        use = g[clear & (pk[g] >= 0) & (sb[g] >= 0) & (eb[g] >= 0)] if len(g) else g
        R, ok = fs.stack(Y, pk[use], sb[use], eb[use], W, order) if len(use) else (np.empty((0, len(lag))), np.zeros(0, bool))
        use = use[ok]
        m_in, m_af, d = numbers(R)
        good = np.isfinite(d)
        res.append(dict(name=name, idx=use[good], ed=fl[use[good], 4], amp=fl[use[good], 3], m_in=m_in[good], m_af=m_af[good], d=d[good], R=R[good]))
    used = np.concatenate([r['idx'] for r in res]).astype(int)
    j, pp = rng.integers(0, len(used), 4000), rng.integers(0, len(Y), 4000)
    Rn, _ = fs.stack(Y, pp, pp - (pk - sb)[used][j], pp + (eb - pk)[used][j], W, order)
    return res, [float(np.nanstd(v)) for v in numbers(Rn)], Rn


def hour_by_hour(res, Rn, W):
    """Average brightness in each full hour after the peak for every group, with the noise of such an average."""
    lag, hrs = fs.lags(W), np.arange(1, int(W['wmax']))
    each = lambda R: [np.nanmean(R[:, (lag > h) & (lag <= h + 1)], axis=1) for h in hrs]
    ns = [float(np.nanstd(v)) for v in each(Rn)]
    print('hour by hour after the peak, ppm (hours %d to %d):' % (hrs[0], hrs[-1] + 1))
    for r in res:
        if len(r['d']):
            print('   %-36s %s' % (r['name'], ' '.join('%+6.0f' % (1e6 * np.nanmean(v)) for v in each(r['R']))))
            print('   %-36s %s' % ('      noise of that average', ' '.join('%6.0f' % (1e6 * v / np.sqrt(len(r['d']))) for v in ns)))


def by_size(res, s1):
    """All usable flares in a few groups by energy, and two fits of how the extra light depends on flare size:
    switched on above one size (a reflex with a danger level) or growing with size (an afterglow)."""
    E, d = np.concatenate([r['ed'] for r in res]), np.concatenate([r['d'] for r in res])
    if len(d) < 12:
        return
    print('all %d usable flares by size:' % len(d))
    for g in np.array_split(np.argsort(E), 5 if len(d) >= 40 else 4):
        print('   energy %5.0f-%-5.0f s, %2d flares: %+6.0f +- %4.0f ppm' % (E[g].min(), E[g].max(), len(g), 1e6 * d[g].mean(), 1e6 * s1 / np.sqrt(len(g))))
    chi = lambda m: float(((d - m) ** 2).sum() / s1 ** 2)
    grow = min((chi((d * E ** p).sum() / (E ** (2 * p)).sum() * E ** p), p) for p in np.arange(0.1, 3.01, 0.05))
    onoff = min((chi(np.where(E >= th, d[E >= th].mean(), 0.0)), th) for th in np.unique(E) if 3 <= (E >= th).sum() <= len(E) - 3)
    print('   chi-square: growing with flare size (best power %.2f) %.1f; switched on above %.0f s %.1f. A few units either way decide nothing.' % (grow[1], grow[0], onoff[1], onoff[0]))


def how_common(out_dir, mission, ident):
    """How strong the star's afterglow is compared with every other star of the run."""
    path = os.path.join(out_dir, 'summary.csv')
    if not os.path.exists(path):
        return
    rows = list(csv.DictReader(open(path)))
    me = [r for r in rows if r['mission'] == mission and int(r['id']) == int(ident)]
    out = []
    for k, name in (('excess_05_2h_ppm', '0.5-2 h'), ('excess_2_4h_ppm', '2-4 h'), ('excess_3_8h_ppm', '3-8 h')):
        v = np.array([float(r[k]) for r in rows if r.get(k) not in ('', 'None', None)])
        if me and me[0].get(k) not in ('', 'None', None):
            out.append('%s after the peak %+.0f ppm, stronger than %.0f%% of stars' % (name, float(me[0][k]), 100 * (v < float(me[0][k])).mean()))
    if out:
        print('size of its afterglow among the stars of this run: ' + '; '.join(out))


def mean_se(r, sd):
    n = len(r['d'])
    return (float(r['d'].mean()), sd / np.sqrt(n)) if n else (np.nan, np.nan)


def vet(out_dir, ident, window=None, cache='data', keep=False, plot=True):
    mission, w, H, step_ppm, said, score = flagged(out_dir, ident, window)
    meta = json.load(open(os.path.join(out_dir, '%s_%d.json' % (mission, int(ident)))))
    t, f, nfiles, mb, rate = download_all(mission, ident, cache, keep, 'long' if meta.get('cadence_s', 0) > 300 else 'short', ffi=bool(meta.get('files_ffi')))
    listed = meta.get('flares_from') == 'published list'
    S, W, rng = fs.prepare(t, f, mission, pmax_phase=6.0 if listed else 2.5, known=fs.kepler_flares(ident) if listed else None, rate=rate), fs.WINDOWS[w], np.random.default_rng(5)
    fs.set_bin(S['dt'])
    fl = S['fl']
    rank = np.argsort(-fl[:, 4])
    nbig = max(1, int(round(dict(fs.CLASSES + [('all', 1.0)])[meta['cls']] * len(fl))))
    big, rest = rank[:nbig], rank[nbig:]
    groups = [('the biggest (the search used these)', big), ('middle', rest[:len(rest) // 2]), ('smallest', rest[len(rest) // 2:])]
    ends = 24 * (fl[big, 2] - fl[big, 1])
    a0 = float(np.median(ends)) + ag.SETTLE
    res, sd, Rn = measure(S, f, W, H, a0, big, groups, rng)
    f2 = f.copy()                                   # the same star with a fake step after every flare it has
    on = np.zeros(len(t), bool)
    for tp in fl[:, 1]:
        on |= (t >= tp + 5 / 1440) & (t < tp + H / 24)
    f2[on] += 1e-6 * step_ppm
    res2, _, _ = measure(S, f2, W, H, a0, big, groups, rng)

    print('%s %s: %s window set, score %.2f, the search says "%s"; best step %.0f ppm ending %.2f h after the flare peak' % (mission, ident, w, score, said, step_ppm, H))
    print('downloaded %d files, %.0f MB%s; %d flares found, the search used the biggest %d (%s)' % (nfiles, mb, '' if keep else ' (deleted again)', len(fl), nbig, meta['cls']))
    if nfiles != meta.get('files'):
        print('note: the archive now has %d files for this star; the search had %s' % (nfiles, meta.get('files')))
    print('measured for each flare: brightness %.1f-%.1f h after the peak minus brightness %.1f-%.1f h after it; noise of one flare %.0f ppm' % (a0, H, H, min(H + AFTER_H, W['wmax']), 1e6 * sd[2]))
    print('   %-36s %6s %10s %9s   %-22s %s' % ('group', 'flares', 'energy(s)', 'height(%)', 'step minus after (ppm)', 'with a fake step after every flare'))
    for r, r2 in zip(res, res2):
        (m, se), (m2, _) = mean_se(r, sd[2]), mean_se(r2, sd[2])
        if len(r['d']):
            print('   %-36s %6d %10.1f %9.2f   %+7.0f +- %-11.0f %+7.0f' % (r['name'], len(r['d']), np.median(r['ed']), 100 * np.median(r['amp']), 1e6 * m, 1e6 * se, 1e6 * m2))
        else:
            print('   %-36s %6d' % (r['name'], 0))
    small = dict(d=np.concatenate([r['d'] for r in res[1:]]), ed=np.concatenate([r['ed'] for r in res[1:]]))
    small2 = np.concatenate([r['d'] for r in res2[1:]])
    (db, sb_), (ds, ss) = mean_se(res[0], sd[2]), mean_se(small, sd[2])
    verdict = 'cannot tell: no usable smaller flares'
    if len(small['d']) and len(res[0]['d']):
        ratio = float(small['ed'].mean() / res[0]['ed'].mean())
        adds = float(small2.mean() - ds)                    # what the fake step added to the smaller flares' number
        able = adds > SHORT_BY * ss                         # would a real step of that size have been visible in them at all?
        short = (adds - ds) / ss                            # a real step leaves them at `adds` or above
        z_grow = (ratio * db - ds) / np.hypot(ratio * sb_, ss)
        print('all %d smaller flares together: %+.0f +- %.0f ppm (the biggest: %+.0f +- %.0f)' % (len(small['d']), 1e6 * ds, 1e6 * ss, 1e6 * db, 1e6 * sb_))
        print('   a step of the flagged size shows in them as %+.0f (measured by adding a fake one after every flare)%s' % (1e6 * adds, '' if able else ': too little to see'))
        print('   so they fall short of the flagged step by %.1f sigma' % short)
        print('   an afterglow growing in proportion to flare energy (theirs is %.2f of the biggest) would give %+.0f: they are %.1f sigma from that' % (ratio, 1e6 * ratio * db, z_grow))
        if able and ds > SHORT_BY * ss and ds >= 0.5 * adds:
            verdict = 'the smaller flares show it too: the step follows every flare, look harder'
        elif able and short >= SHORT_BY:
            verdict = 'no step after the smaller flares: it does not follow every flare. An afterglow does that, and so does a reflex with a danger level. Not settled.'
        else:
            verdict = 'cannot tell from the smaller flares'
    hour_by_hour(res, Rn, W)
    by_size(res, sd[2])
    how_common(out_dir, mission, ident)
    print('verdict: ' + verdict)
    if plot:
        picture(os.path.join(out_dir, '%s_%d_vet.png' % (mission, int(ident))), '%s %s' % (mission, ident), res, res2, sd, W, H, a0)
    return verdict


def picture(path, title, res, res2, sd, W, H, a0):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    lag, cols = fs.lags(W), ['#eb6834', '#2a78d6', '#3a9a5c']
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 3.8))
    hb = 0.5                                              # half-hour bins, to make the averages readable
    edges = np.arange(-2, min(H + AFTER_H + 2, W['post']) + 1e-9, hb)
    for r, c in zip(res, cols):
        if len(r['d']):
            m = np.nanmean(r['R'], axis=0)
            y = [np.nanmean(m[(lag > a) & (lag <= a + hb)]) if np.isfinite(m[(lag > a) & (lag <= a + hb)]).any() else np.nan for a in edges[:-1]]
            ax.plot(edges[:-1] + hb / 2, 1e6 * np.array(y), color=c, lw=1.3, label='%s: %d flares' % (r['name'], len(r['d'])))
    ax.axvspan(a0, H, color='0.9'); ax.axhline(0, color='0.5', lw=0.6); ax.axvline(0, color='0.5', lw=0.6)
    ax.set_xlabel('hours after the flare peak (grey: the flagged step)'); ax.set_ylabel('ppm'); ax.legend(fontsize=7, frameon=False)
    ax.set_title(title + ': average after flares of three sizes', fontsize=9, loc='left')
    for r, c in zip(res, cols):
        bx.errorbar(r['ed'], 1e6 * r['d'], yerr=1e6 * sd[2], fmt='o', ms=3, lw=0.5, color=c, alpha=0.6)
        if len(r['d']):
            bx.errorbar([np.median(r['ed'])], [1e6 * r['d'].mean()], yerr=[1e6 * sd[2] / np.sqrt(len(r['d']))], fmt='s', ms=8, lw=1.6, color=c, mec='k')
    if len(res[0]['d']):
        x = np.array([min(r['ed'].min() for r in res if len(r['d'])), max(r['ed'].max() for r in res if len(r['d']))])
        db, eb_ = res[0]['d'].mean(), np.median(res[0]['ed'])
        bx.plot(x, 1e6 * db * np.ones(2), color='0.2', lw=1, ls='--', label='same after every flare')
        bx.plot(x, 1e6 * db * x / eb_, color='0.2', lw=1, ls=':', label='in proportion to flare energy')
    bx.set_xscale('log'); bx.axhline(0, color='0.5', lw=0.6)
    bx.set_xlabel('flare energy (equivalent duration, s)'); bx.set_ylabel('step minus the hours after it, ppm'); bx.legend(fontsize=7, frameon=False)
    bx.set_title('one dot per flare, squares: group averages', fontsize=9, loc='left')
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)
    print('picture: ' + path)


def main():
    ap = argparse.ArgumentParser(description='Stage 3: does a flagged step also follow the star\'s smaller flares?')
    ap.add_argument('out_dir'); ap.add_argument('--id', required=True)
    ap.add_argument('--window', choices=list(ag.SETS)); ap.add_argument('--cache', default='data')
    ap.add_argument('--keep', action='store_true', help='keep the downloaded files')
    a = ap.parse_args()
    vet(a.out_dir, a.id, a.window, a.cache, a.keep)


if __name__ == '__main__':
    main()
