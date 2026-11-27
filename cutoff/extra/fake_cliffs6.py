#!/usr/bin/env python3
"""fake_cliffs6.py: what would the search of search6.py have found? Hide a known share of light in real stars and judge them again.

    python extra/fake_cliffs6.py kepler                                   # 3,000 judged stars of one patch, at random
    python extra/fake_cliffs6.py hot kepler north mid cap2 cap3 cap4 cap5  # judged hot stars of the patches named, pooled (at most 1,500 a patch)

Needs `search4.py events` and `search6.py judge`. As fake_cliffs4.py and fake_cliffs3.py: in each star, for several cutoffs and depths, the
brightness bluer than the cutoff is lowered by that share in every image, the star is fitted again at the cutoff
and its two neighbours and scored as in the search: against its colour group, or, for a hot star, against the
depth the trend with temperature and gravity expects for it.

New here: a fake cliff that scores 4 or more is put through the two checks of search6.py (the images next to
the cutoff, the star's core); if a check makes it void, the cliff counts as not found.

As in fake_cliffs4.py, the faked star is put through the rule against brief changes first; if the rule sets it aside,
the cliff counts as not found. And the bar to clear is the higher of two: the patch's own (its highest real score
plus half a point, at least 5) and that of the patch that sets the bars for all. A second table uses the patch's
own bars alone, as tests 02 and 03 did, so that the numbers can be compared.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import patch as P
import search2, search3, search4, search6

HOT_CAP = 1500

CUTS = (0.90, 0.98, 1.20, 1.30, 1.45)
CUTS_HOT = (0.86, 0.90, 0.98, 1.20, 1.45)
DEPTHS = (0.05, 0.08, 0.10, 0.15, 0.20)
_R = {}


def init(name, cuts):
    search2.init(name)
    z = np.load(os.path.join(P.out_dir(name), 'search6_groups.npz'))
    _R.update({k: z[k] for k in z.files})
    _R['cuts'] = cuts
    _R['row'] = {int(s): i for i, s in enumerate(z['hot_star'])}


def star(args):
    s_, a, b, g = args
    G = search2._G; step = G['step']
    r = G['rows'][a:b]
    det, mjd = G['img']['det'][r['img']], G['img']['mjd'][r['img']]
    k, _ = search2.clean(r, det)
    w, f, d, t = r['wave'][k].astype(float), r['f5'][k].astype(float), det[k].astype(float), mjd[k].astype(float)
    f3 = r['f3'][k].astype(float)
    cuts = _R['cuts']
    hr = _R['row'].get(int(s_)) if g == search3.GROUPS else None
    mid = _R['hot_M'][hr] if hr is not None else _R['mid'][g]
    inn = _R['hot_I'][hr] if hr is not None else _R['inner'][g]
    sc = np.full((len(DEPTHS), len(cuts)), np.nan); aside = np.zeros((len(DEPTHS), len(cuts)), bool); void = np.zeros((len(DEPTHS), len(cuts)), bool)
    for ic, c in enumerate(cuts):
        j0 = int(np.argmin(abs(search3.GRID - c)))
        for idp, dp in enumerate(DEPTHS):
            fi = f * np.where(w < c, 1 - dp, 1.0)
            try:
                ev = search4.brief(w, d, t, search4.residuals(step, w, fi, d))
                aside[idp, ic] = bool(ev[3]) or bool(ev[4])
            except Exception:
                pass
            zz = []; cmid = np.nan
            for j in (j0 - 1, j0, j0 + 1):
                cc = search3.GRID[j]
                if ((w >= cc - search3.LOCAL) & (w < cc)).sum() < search3.NEED or ((w >= cc) & (w < cc + search3.LOCAL)).sum() < search3.NEED or not np.isfinite(mid[j]):
                    zz = None; break
                try:
                    q = step.fit(w, fi, d, cc)
                except Exception:
                    zz = None; break
                if not (np.isfinite(q['cliff']) and q['cliff_err'] > 0):
                    zz = None; break
                zz.append((100 * q['cliff'] - mid[j]) / np.hypot(100 * q['cliff_err'], inn[j]))
                if j == j0:
                    cmid = 100 * float(q['cliff'])
            if zz is not None:
                sc[idp, ic] = np.median(zz)
                if sc[idp, ic] >= search6.MINS:
                    try:
                        why, _ = search6.checks(step, w, fi, f3 * np.where(w < c, 1 - dp, 1.0), d, float(search3.GRID[j0]), cmid)
                    except Exception:
                        why = 'x'
                    void[idp, ic] = bool(why)
    return s_, sc, aside, void


def run(name, hot):
    from multiprocessing import Pool
    out = P.out_dir(name)
    ref = np.load(os.path.join(out, 'search6_groups.npz'))
    rows = np.load(os.path.join(out, 'rows.npy'), mmap_mode='r')
    col = np.array(rows['star'])
    if hot:
        pick = np.where(ref['judged_group'] == search3.GROUPS)[0]
        if len(pick) > HOT_CAP:
            pick = np.sort(np.random.default_rng(7).choice(pick, HOT_CAP, replace=False))
    else:
        pick = np.random.default_rng(7).choice(len(ref['judged_star']), min(3000, len(ref['judged_star'])), replace=False)
    jobs = []
    for o in pick:
        s_ = int(ref['judged_star'][o])
        jobs.append((s_, int(np.searchsorted(col, s_)), int(np.searchsorted(col, s_, side='right')), int(ref['judged_group'][o])))
    cuts = CUTS_HOT if hot else CUTS
    with Pool(6, initializer=init, initargs=(name, cuts)) as pool:
        res = list(pool.imap_unordered(star, jobs, chunksize=50))
    mjy = dict(zip(ref['judged_star'].tolist(), ref['judged_mjy'].tolist()))
    zone = [[i for i, (lo, up) in enumerate(ref['zones']) if lo - 1e-9 <= c < up - 1e-9][0] for c in cuts]
    return {'star': np.array([r[0] for r in res]), 'score': np.array([r[1] for r in res]), 'aside': np.array([r[2] for r in res]), 'void': np.array([r[3] for r in res]), 'mjy': np.array([mjy[r[0]] for r in res]),
            'own': ref['zone_bar'][zone], 'common': np.maximum(ref['zone_bar'], ref['ref_bar'])[zone], 'cuts': cuts, 'zones': ref['zones'], 'zone_bar': ref['zone_bar'], 'ref_bar': ref['ref_bar']}


def table(found, cuts, fmt='%5.0f%% '):
    print('   hidden   ' + '  '.join('%.2f um' % c for c in cuts))
    for idp, dp in enumerate(DEPTHS):
        print('   %3.0f%%     ' % (100 * dp) + '  '.join(fmt % (100 * found[:, idp, ic].mean()) for ic in range(len(cuts))))


def main():
    if sys.argv[1] == 'hot':
        packs = [run(n, True) for n in sys.argv[2:]]
        found = np.concatenate([(p['score'] >= p['common'][None, None, :]) & ~p['aside'] & ~p['void'] for p in packs])
        own = np.concatenate([(p['score'] >= p['own'][None, None, :]) & ~p['aside'] & ~p['void'] for p in packs])
        lost = np.concatenate([(p['score'] >= p['common'][None, None, :]) & ~p['aside'] & p['void'] for p in packs])
        print('%d hot stars (by colour or by Gaia\'s class) of %s; each judged against the trend of the hot stars with temperature and gravity where it has both' % (len(found), ', '.join(sys.argv[2:])))
        print('\nshare of them in which a sharp fake cliff is found; bar: the higher of the patch\'s own and the common one')
        table(found, packs[0]['cuts'])
        print('\nthe same with each patch\'s own bars alone')
        table(own, packs[0]['cuts'])
        print('\nshare of them whose fake cliff cleared the bar and was then made void by the two checks (these count as not found above)')
        table(lost, packs[0]['cuts'], '%5.1f%% ')
        return
    name = sys.argv[1]
    p = run(name, False)
    np.savez_compressed(os.path.join(P.out_dir(name), 'fake_cliffs6.npz'), star=p['star'], score=p['score'], aside=p['aside'], void=p['void'], mjy=p['mjy'], cuts=np.array(p['cuts']), depths=np.array(DEPTHS))
    found = (p['score'] >= p['common'][None, None, :]) & ~p['aside'] & ~p['void']; own = (p['score'] >= p['own'][None, None, :]) & ~p['aside'] & ~p['void']
    lost = (p['score'] >= p['common'][None, None, :]) & ~p['aside'] & p['void']
    bright = p['mjy'] >= 20
    print('%d real stars; bar to clear in each zone of cutoffs (the higher of the patch\'s own and the common one): %s' % (
        len(found), ', '.join('%.2f to %.2f um: %.1f' % (z_[0], z_[1], b_) for z_, b_ in zip(p['zones'], np.maximum(p['zone_bar'], p['ref_bar'])))))
    print('   the patch\'s own bars: %s' % ', '.join('%.1f' % b_ for b_ in p['zone_bar']))
    for lab, m in (('all stars', np.ones(len(found), bool)), ('stars of 20 mJy and more', bright), ('stars fainter than 20 mJy', ~bright)):
        print('\nshare of %s (%d) in which a sharp fake cliff is found, by cutoff (columns) and share of light hidden (rows)' % (lab, m.sum()))
        table(found[m], p['cuts'])
    print('\nthe same for all stars with the patch\'s own bars alone, as in tests 02 and 03')
    table(own, p['cuts'])
    print('\nshare of all stars whose fake cliff the rule against brief changes set aside (these count as not found above)')
    table(p['aside'], p['cuts'], '%5.1f%% ')
    print('\nshare of all stars whose fake cliff cleared the bar and was then made void by the two checks (these count as not found above)')
    table(lost, p['cuts'], '%5.1f%% ')


if __name__ == '__main__':
    main()
