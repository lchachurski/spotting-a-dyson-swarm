#!/usr/bin/env python3
"""search5.py: the cliff search of search4.py with three more rules. Written in the night of 19 to 20 November 2026.

    python extra/gaia_extra.py kepler north mid cap2 cap3 cap4 cap5      # two more Gaia tables per patch, once
    python extra/search5.py judge kepler north mid cap2 cap3 cap4 cap5

Needs for every patch named: `search3.py <name> scan`, `search4.py events <name>` and the two tables of
gaia_extra.py. The first patch named sets the bars the other patches are held against.

Why a fifth version. Test 04 ended with three things the search did not use. The rules below were fixed before
any new score was looked at; the only numbers looked at first were counts of stars.

4. Hot stars by Gaia's class. search4 knew a hot star by its colour (BP-RP below 0.25). A hot star behind dust is
   redder than that, was judged among cooler stars, and its own step near 0.86 micrometres stood out there: the
   highest score of test 04 was such a star. Now a star is judged with the hot stars if its colour is below 0.25
   or if Gaia's module for hot stars (ESP-HS) classes it O, B or A.
5. Hot stars by temperature and gravity. Test 04 found that the step of hot stars grows as their gravity falls.
   For hot stars that have a temperature and a gravity from that Gaia module, the depth expected at each trial
   cutoff is now a fitted trend: a + b t + c t^2 + d g, with t the temperature in thousands of kelvin from
   9,500 K and g the logarithm of gravity from 3.8. It is fitted over the hot stars of all patches named, by
   least squares, three rounds, leaving out stars more than 3.5 robust spreads off. Temperature and gravity are
   held inside the range that 98% of the fitted stars cover, so that a few extreme stars are not judged on an
   extrapolation. The spread that belongs to the stars is that of the residuals. A cutoff with fewer than 60
   such stars, and a hot star without the two numbers, falls back on the plain middle and spread of the hot
   group, as in search4.
6. Stars that Gaia saw change. A star that Gaia lists as variable and whose G brightness ranged over 0.05
   magnitudes (5%) or more in Gaia's own record is set aside and listed, like the stars that changed between
   two SPHEREx visits. Gaia lists 5.8% of the stars judged in test 04 as variable, most of them by a percent
   or less, which cannot make a cliff of the size the bars ask for; so the flag alone is not used. The 5% is a
   choice: Gaia's range is the largest minus the smallest of several dozen measurements over 34 months.

Everything else is as in search4.py.
"""
import csv, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search4
from search3 import GRID, LEFT_OUT, GROUPS, ZONES, rob

RANGE = 0.05                # magnitudes in Gaia's G
T0, G0 = 9500.0, 3.8
NEED = 60
CLIP = 3.5


def table(name, kind):
    out = {}
    with open(os.path.join(P.CAT, '%s_%s.csv' % (kind, name))) as fh:
        for r in csv.DictReader(fh):
            out[int(r['source_id'])] = r
    return out


def num(r, k):
    try:
        return float(r[k])
    except (KeyError, TypeError, ValueError):
        return float('nan')


def prepare(name):
    p = search4.prepare(name)
    d, idx = p['d'], p['idx']
    ids = [int(s) for s in d['source_id'][idx]]
    vari, hot = table(name, 'vari'), table(name, 'hot')
    rng = np.array([num(vari[s], 'range_mag_g_fov') if s in vari else np.nan for s in ids])
    listed = np.array([s in vari for s in ids])
    aside = np.isfinite(rng) & (rng >= RANGE)
    print('Gaia variables: %d of the %d stars left are listed as variable by Gaia (%.2f%%); G range of %.2f mag or more: %d (%.2f%%), set aside' % (
        listed.sum(), len(ids), 100 * listed.mean(), RANGE, aside.sum(), 100 * aside.mean()))
    cls = {}
    for o in np.where(aside)[0]:
        c = vari[ids[o]].get('best_class_name') or 'no class'
        cls[c] = cls.get(c, 0) + 1
    print('   their classes in Gaia: %s' % ', '.join('%s %d' % kv for kv in sorted(cls.items(), key=lambda kv: -kv[1])[:10]))
    with open(os.path.join(p['out'], 'search5_variable.csv'), 'w', newline='') as fh:
        wr = csv.writer(fh); wr.writerow(['source_id', 'ra', 'dec', 'rp', 'bp_rp', 'mjy', 'gaia_g_range_mag', 'gaia_g_trimmed_range_mag', 'gaia_g_std_mag', 'gaia_measurements', 'gaia_class', 'gaia_class_score'])
        for o in np.where(aside)[0][np.argsort(-rng[aside])]:
            i = idx[o]; v = vari[ids[o]]
            wr.writerow([ids[o], round(float(d['ra'][i]), 6), round(float(d['dec'][i]), 6), round(float(d['rp'][i]), 3), round(float(p['col'][o]), 3), round(float(d['mjy'][i]), 2),
                         v['range_mag_g_fov'], v['trimmed_range_mag_g_fov'], v['std_dev_mag_g_fov'], v['num_selected_g_fov'], v['best_class_name'], v['best_class_score']])
    keep = ~aside
    for k in ('idx', 'col', 'hot', 'depth', 'err', 'ok'):
        p[k] = p[k][keep]
    ids = [s for s, k in zip(ids, keep) if k]
    by_class = np.array([s in hot for s in ids])
    p['hot_colour'] = p['hot'].copy()
    p['hot'] = p['hot'] | by_class
    p['hteff'] = np.array([num(hot[s], 'teff_esphs') if s in hot else np.nan for s in ids])
    p['hlogg'] = np.array([num(hot[s], 'logg_esphs') if s in hot else np.nan for s in ids])
    p['hred'] = np.array([num(hot[s], 'ebpminrp_esphs') if s in hot else np.nan for s in ids])
    p['hcls'] = np.array([hot[s]['spectraltype_esphs'] if s in hot else '' for s in ids])
    p['aside_variable'] = int(aside.sum())
    print('hot stars: %d by colour, %d more by Gaia\'s class alone (their colours: median %.2f, up to %.2f); %d of all hot stars have a temperature and a gravity' % (
        p['hot_colour'].sum(), (by_class & ~p['hot_colour']).sum(), np.median(p['col'][by_class & ~p['hot_colour']]) if (by_class & ~p['hot_colour']).any() else np.nan,
        p['col'][by_class & ~p['hot_colour']].max() if (by_class & ~p['hot_colour']).any() else np.nan, (p['hot'] & np.isfinite(p['hteff']) & np.isfinite(p['hlogg'])).sum()))
    return p


def design(teff, logg, lim):
    t = np.clip((teff - T0) / 1000.0, lim[0], lim[1]); g = np.clip(logg - G0, lim[2], lim[3])
    return np.stack([np.ones(len(t)), t, t * t, g], axis=1)


def trend(depth, err, ok, teff, logg):
    """Per cutoff: the depth of hot stars as a trend with temperature and gravity, and the spread that belongs to the stars."""
    have = np.isfinite(teff) & np.isfinite(logg)
    t, g = (teff[have] - T0) / 1000.0, logg[have] - G0
    lim = (np.percentile(t, 1), np.percentile(t, 99), np.percentile(g, 1), np.percentile(g, 99))
    X = design(teff, logg, lim)
    coef = np.full((len(GRID), 4), np.nan); inn = np.full(len(GRID), np.nan); nfit = np.zeros(len(GRID), int)
    for j in range(len(GRID)):
        m = ok[:, j] & have
        if m.sum() < NEED:
            continue
        y, A = depth[m, j], X[m]
        use = np.ones(len(y), bool)
        for _ in range(3):
            b = np.linalg.lstsq(A[use], y[use], rcond=None)[0]
            r = y - A @ b
            use = abs(r) <= CLIP * max(rob(r[use]), 1e-6)
        coef[j] = b; nfit[j] = m.sum()
        inn[j] = np.sqrt(max(rob(r) ** 2 - np.median(err[m, j]) ** 2, 0.0))
    return coef, inn, lim, nfit


def score(p, mid_hot, inn_hot, coef, inn_tr, lim):
    depth, err, ok, col, hot = p['depth'], p['err'], p['ok'], p['col'], p['hot']
    edges = np.quantile(col[~hot], np.linspace(0, 1, GROUPS + 1)); edges[-1] += 1e-6
    grp = np.where(hot, GROUPS, np.clip(np.digitize(col, edges) - 1, 0, GROUPS - 1))
    mid = np.full((GROUPS + 1, len(GRID)), np.nan); inn = np.full((GROUPS + 1, len(GRID)), np.nan)
    mid[GROUPS], inn[GROUPS] = mid_hot, inn_hot
    for g in range(GROUPS):
        m = grp == g
        mid[g], inn[g] = search4.middle(depth[m], err[m], ok[m])
    M, I = mid[grp].copy(), inn[grp].copy()
    tr = hot & np.isfinite(p['hteff']) & np.isfinite(p['hlogg'])
    fitted = np.isfinite(coef[:, 0])
    if tr.any() and fitted.any():
        pred = design(p['hteff'][tr], p['hlogg'][tr], lim) @ coef[fitted].T
        rows, cols = np.where(tr)[0], np.where(fitted)[0]
        M[np.ix_(rows, cols)] = pred
        I[np.ix_(rows, cols)] = inn_tr[fitted][None, :]
    with np.errstate(all='ignore'):
        zrel = np.where(ok, (depth - M) / np.sqrt(err ** 2 + I ** 2), np.nan)
    zrel[:, (GRID >= LEFT_OUT[0] - 1e-9) & (GRID <= LEFT_OUT[1] + 1e-9)] = np.nan
    zs = np.full(zrel.shape, np.nan)
    trio = np.stack([zrel[:, :-2], zrel[:, 1:-1], zrel[:, 2:]])
    full = np.isfinite(trio).all(0)
    zs[:, 1:-1] = np.where(full, np.median(np.where(np.isfinite(trio), trio, 0), 0), np.nan)
    has = np.isfinite(zs).any(1)
    low = np.where(np.isfinite(zs), zs, -np.inf)
    p['score'] = np.where(has, low.max(1), np.nan); p['jbest'] = np.where(has, low.argmax(1), 0)
    sel = [(GRID >= lo - 1e-9) & (GRID < up - 1e-9) for lo, up in ZONES]
    p['ztop'] = np.array([low[:, s].max(1) for s in sel]).T
    p['jzone'] = np.array([np.where(np.isfinite(low[:, s].max(1)), low[:, s].argmax(1), 0) + int(np.where(s)[0][0]) for s in sel]).T
    p['zone_top'] = p['ztop'].max(0); p['own_bar'] = np.maximum(5.0, p['zone_top'] + 0.5)
    p.update(zs=zs, has=has, grp=grp, mid=mid, inn=inn, edges=edges, M=M, I=I, tr=tr)


def line(p, o, j):
    d, i = p['d'], p['idx'][o]
    near = ' '.join('%+.0f' % p['depth'][o, jj] if 0 <= jj < len(GRID) and np.isfinite(p['depth'][o, jj]) else '.' for jj in range(j - 2, j + 3))
    kind = ('hot %s %5.0f K g %.1f' % (p['hcls'][o] or '-', p['hteff'][o], p['hlogg'][o])) if p['hot'][o] else ''
    return '   %-20d %6.2f %6.2f %6.0f %5.1f %7.1f %4d %5.1f | %6.2f %+7.1f %5.1f %+7.1f %6.1f | %s | %s' % (
        d['source_id'][i], d['rp'][i], p['col'][o], d['teff'][i], d['logg'][i], d['mjy'][i], d['images'][i], d['scatter'][i], GRID[j], p['depth'][o, j], p['err'][o, j], p['M'][o, j],
        p['zs'][o, j], near, kind)


HEAD = '   %-20s %6s %6s %6s %5s %7s %4s %5s | %6s %7s %5s %7s %6s | %s | %s' % ('Gaia DR3', 'RP', 'BP-RP', 'teff', 'logg', 'mJy', 'img', 'scat%', 'cut um', 'cliff%', '+-', 'expect%', 'score',
                                                                                'depth at cut-0.02 .. cut+0.02, %', 'hot star: class, temperature, gravity (Gaia)')


def judge(names, show=20):
    packs = [prepare(n) for n in names]
    cat = lambda k: np.concatenate([p[k][p['hot']] for p in packs])
    hd, he, ho, ht, hg = cat('depth'), cat('err'), cat('ok'), cat('hteff'), cat('hlogg')
    mid_hot, inn_hot = search4.middle(hd, he, ho)
    coef, inn_tr, lim, nfit = trend(hd, he, ho, ht, hg)
    print('\n' + '=' * 30 + ' hot stars, all patches together ' + '=' * 30)
    print('%d hot stars (%s); %d with a temperature and a gravity. Trend fitted at %d of the %d cutoffs; temperature held to %.0f to %.0f K, log g to %.2f to %.2f' % (
        len(hd), ', '.join('%s %d' % (p['name'], p['hot'].sum()) for p in packs), (np.isfinite(ht) & np.isfinite(hg)).sum(), int(np.isfinite(coef[:, 0]).sum()), len(GRID),
        T0 + 1000 * lim[0], T0 + 1000 * lim[1], G0 + lim[2], G0 + lim[3]))
    print('   cutoff   plain middle  plain spread | trend: at 9,500 K and log g 3.8   per 1000 K   per unit log g   spread left   stars')
    for c in (0.84, 0.86, 0.88, 0.90, 0.95, 1.00, 1.20, 1.30, 1.45):
        j = int(np.argmin(abs(GRID - c)))
        print('   %.2f um   %+8.1f%%   %8.1f%%    | %+24.1f%%   %+10.2f   %+14.2f   %10.1f%%   %5d' % (GRID[j], mid_hot[j], inn_hot[j], coef[j, 0], coef[j, 1], coef[j, 3], inn_tr[j], nfit[j]))
    for p in packs:
        score(p, mid_hot, inn_hot, coef, inn_tr, lim)
    ref = packs[0]['own_bar']
    for p in packs:
        d, idx, zs, has, sc, jb = p['d'], p['idx'], p['zs'], p['has'], p['score'], p['jbest']
        v = sc[has]
        print('\n' + '-' * 30 + ' ' + p['name'] + ' ' + '-' * 30)
        print('cliffs: %d stars judged (%d of them hot, %d of those on the trend). Uncertainty of a cliff in one star: %.1f%% at the median' % (
            has.sum(), int((p['hot'] & has).sum()), int((p['tr'] & has).sum()), np.nanmedian(p['err'])))
        print('score against look-alikes: median %.1f, 99%% of stars below %.1f, 99.9%% below %.1f, highest %.1f' % (np.median(v), np.percentile(v, 99), np.percentile(v, 99.9), v.max()))
        print('   at or above 4: %d   5: %d   6: %d   7: %d   8: %d' % tuple(int((v >= t).sum()) for t in (4, 5, 6, 7, 8)))
        for zi, (lo, up) in enumerate(ZONES):
            print('   cutoffs %.2f to %.2f um: highest score %.1f, own bar %.1f, bar of %s %.1f; stars at or above 5: %d; above the bar of %s: %d' % (
                lo, up, p['zone_top'][zi], p['own_bar'][zi], names[0], ref[zi], int((p['ztop'][:, zi] >= 5).sum()), names[0], int((p['ztop'][:, zi] >= ref[zi]).sum()) if p is not packs[0] else 0))
        hv = sc[has & p['hot']]
        if len(hv):
            print('   hot stars alone: median %.1f, highest %.1f; at or above 4: %d   5: %d' % (np.median(hv), hv.max(), int((hv >= 4).sum()), int((hv >= 5).sum())))
        p['flag'] = (p['ztop'] >= ref[None, :]).any(1) if p is not packs[0] else np.zeros(len(idx), bool)
        hsel = has & p['hot']
        np.savez(os.path.join(p['out'], 'search5_groups.npz'), edges=p['edges'], mid=p['mid'], inner=p['inn'], judged_star=d['star'][idx][has], judged_group=p['grp'][has],
                 judged_mjy=d['mjy'][idx][has], zone_bar=p['own_bar'], ref_bar=ref, zones=np.array(ZONES), hot_star=d['star'][idx][hsel], hot_M=p['M'][hsel], hot_I=p['I'][hsel])
        np.savez_compressed(os.path.join(p['out'], 'search5_scores.npz'), source_id=d['source_id'][idx][has], bp_rp=p['col'][has], mjy=d['mjy'][idx][has], group=p['grp'][has], score=sc[has],
                            cutoff=GRID[jb[has]], zone_score=p['ztop'][has], zone_cutoff=GRID[p['jzone'][has]], hot=p['hot'][has], on_trend=p['tr'][has])
        order = np.argsort(-np.where(has, sc, -np.inf))
        with open(os.path.join(p['out'], 'search5.csv'), 'w', newline='') as fh:
            wr = csv.writer(fh)
            wr.writerow(['source_id', 'ra', 'dec', 'rp', 'bp_rp', 'teff', 'logg', 'mjy', 'images', 'scatter_pct', 'f7_over_f5', 'score', 'cutoff_um', 'cliff_pct', 'cliff_err_pct', 'expected_pct',
                         'hot_group', 'gaia_hot_class', 'gaia_hot_teff', 'gaia_hot_logg', 'gaia_hot_reddening'])
            for o in order[:2000]:
                i = idx[o]; j = jb[o]
                wr.writerow([d['source_id'][i], round(float(d['ra'][i]), 6), round(float(d['dec'][i]), 6), round(float(d['rp'][i]), 3), round(float(p['col'][o]), 3), d['teff'][i], d['logg'][i],
                             round(float(d['mjy'][i]), 2), int(d['images'][i]), round(float(d['scatter'][i]), 2), round(float(d['f75'][i]), 3), round(float(sc[o]), 2), GRID[j],
                             round(float(p['depth'][o, j]), 2), round(float(p['err'][o, j]), 2), round(float(p['M'][o, j]), 2), int(p['hot'][o]), p['hcls'][o],
                             '' if not np.isfinite(p['hteff'][o]) else round(float(p['hteff'][o])), '' if not np.isfinite(p['hlogg'][o]) else round(float(p['hlogg'][o]), 2),
                             '' if not np.isfinite(p['hred'][o]) else round(float(p['hred'][o]), 2)])
        print('the %d highest:' % show); print(HEAD)
        for o in order[:show]:
            print(line(p, o, jb[o]))

    print('\n' + '=' * 30 + ' all patches ' + '=' * 30)
    print('bars, set by %s (highest score there plus half a point, at least 5): %s' % (names[0], ', '.join('%.2f to %.2f um: %.1f' % (lo, up, b) for (lo, up), b in zip(ZONES, ref))))
    print('%-8s %8s %8s %8s %8s %6s | %s | %s' % ('patch', 'judged', 'changed', 'brief', 'Gaia var', 'hot', 'highest score by zone', 'stars above the bars of ' + names[0]))
    for p in packs:
        print('%-8s %8d %8d %8d %8d %6d | %s | %s' % (p['name'], p['has'].sum(), p['aside_changed'], p['aside_brief'], p['aside_variable'], int((p['hot'] & p['has']).sum()),
                                                      '  '.join('%5.1f' % t for t in p['zone_top']), '-' if p is packs[0] else str(int(p['flag'].sum()))))
    print('total judged: %d; set aside for a change between visits: %d; for a brief change alone: %d; for a change in Gaia\'s record: %d; hot stars judged: %d' % (
        sum(int(p['has'].sum()) for p in packs), sum(p['aside_changed'] for p in packs), sum(p['aside_brief'] for p in packs), sum(p['aside_variable'] for p in packs),
        sum(int((p['hot'] & p['has']).sum()) for p in packs)))
    print('\nstars above the bars of %s, zone by zone (each needs a second look before anything is said about it):' % names[0]); print('   patch   ' + HEAD)
    n = 0
    for p in packs[1:]:
        for o in np.where(p['flag'])[0]:
            for zi in range(len(ZONES)):
                if p['ztop'][o, zi] >= ref[zi]:
                    print('   %-7s' % p['name'] + line(p, o, int(p['jzone'][o, zi]))); n += 1
    if not n:
        print('   none')
    print('\nthe stars that hold the bars in %s:' % names[0]); print(HEAD)
    p = packs[0]
    for zi in range(len(ZONES)):
        o = int(np.argmax(p['ztop'][:, zi]))
        print(line(p, o, int(p['jzone'][o, zi])))


if __name__ == '__main__':
    judge(sys.argv[2:] if sys.argv[1] == 'judge' else sys.argv[1:])
