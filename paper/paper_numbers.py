#!/usr/bin/env python3
"""Every number the paper quotes from the search tables, printed in one place.

    ../flarestack/.venv/bin/python paper_numbers.py > paper_numbers.txt

Reads flarestack/out_v3 (TESS), flarestack/out_kepler (Kepler) and flarestack/out_luck (extra/luck_check.py).
"""
import csv, glob, json, os
import numpy as np
FS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'flarestack')
HALF_MIN = 12
TAUS = (500, 1000, 2000, 5000, 10000)


def f(v, d=None):
    return float(v) if v not in (None, '') else d


def ids(path):
    return {l.split()[0] for l in open(path) if l.strip() and not l.startswith('#')}


for name, d, skipfile in (('TESS', 'out_v3', 'left_out.txt'), ('Kepler', 'out_kepler', 'hot_stars.txt')):
    rows = list(csv.DictReader(open(os.path.join(FS, d, 'stage2.csv'))))
    summ = list(csv.DictReader(open(os.path.join(FS, d, 'summary.csv'))))
    skip = ids(os.path.join(FS, d, skipfile))
    searched = {r['id'] for r in rows}
    with_curves = [r for r in summ if r.get('n_short') not in (None, '') or r.get('n_long') not in (None, '')]
    print('=' * 20, name)
    print('stars run: %d; with stacks: %d; in the search table: %d' % (len(summ), len(with_curves), len(rows)))
    print('left out among those with stacks: %d' % sum(1 for r in with_curves if r['id'] in skip))
    if name == 'TESS':
        hot, dips = ids(os.path.join(FS, d, 'hot_stars.txt')), ids(os.path.join(FS, d, 'dips_stars.txt'))
        wc = {r['id'] for r in with_curves}
        print('   of them hotter than 6500 K: %d; failing the inverted test: %d; both: %d' % (len(wc & hot), len(wc & dips), len(wc & hot & dips)))
        ffi = sum(1 for r in summ if r['id'] in searched and f(r.get('files_ffi'), 0) > 0)
        print('   searched stars with 200-s full-frame sectors: %d' % ffi)
    zc = np.array([f(r[k]) for r in rows for k in ('zc_short', 'zc_long') if r.get(k)])
    zo = np.array([f(r[k]) for r in rows for k in ('z_short', 'z_long') if r.get(k)])
    thr = max(5.0, zc.max() + 0.5)
    print('null draws: %d; highest %.2f; next highest %.2f; threshold %.2f' % (len(zc), zc.max(), np.sort(zc)[-2], thr))
    print('null percentiles 50/90/99: %s' % np.round(np.percentile(zc, [50, 90, 99]), 2))
    print('observed stacks: %d; percentiles 50/90/99/100: %s' % (len(zo), np.round(np.percentile(zo, [50, 90, 99, 100]), 2)))
    for w in ('short', 'long'):
        n = np.array([int(r['n_' + w]) for r in rows if r.get('n_' + w)])
        print('%s window: stars with a stack %d; testable (>= %d flares) %d; flares stacked %d (median per star %d)' % (w, len(n), HALF_MIN, (n >= HALF_MIN).sum(), n.sum(), np.median(n)))
    nt = sum(1 for r in rows if max(int(r.get('n_short') or 0), int(r.get('n_long') or 0)) >= HALF_MIN)
    print('testable in at least one window: %d' % nt)
    mode = {}
    for r in rows:
        mode[r['mode']] = mode.get(r['mode'], 0) + 1
    print('detrending mode: %s' % mode)
    high = [r for r in rows if max(f(r.get('z_short'), -9), f(r.get('z_long'), -9)) >= thr]
    tally = {}
    for r in high:
        v = [r['verdict_' + w] for w in ('short', 'long') if f(r.get('z_' + w), -9) >= thr]
        key = 'candidate' if 'candidate' in v else v[0] if len(set(v)) == 1 else ' / '.join(sorted(set(v)))
        tally[key] = tally.get(key, 0) + 1
    print('stars above the threshold: %d -> %s' % (len(high), dict(sorted(tally.items(), key=lambda kv: -kv[1]))))
    print('candidates: %s' % [(r['id'], max(f(r.get('z_short'), -9), f(r.get('z_long'), -9))) for r in rows if r['candidate']])
    print('recovery (number of testable non-candidate stars in which an injected plateau passes all five checks):')
    for hold in (1.5, 2.0, 2.5, 3.0, 4.0, 6.0, 8.0, 10.0):
        w = 'short' if hold <= 3 else 'long'
        v = np.array([f(r.get('found_%gh_ppm' % hold), np.inf) for r in rows if int(r.get('n_' + w) or 0) >= HALF_MIN and r.get('verdict_' + w) != 'candidate'])
        if not len(v) or not np.isfinite(v).any():
            print('   %4.1f h: none recovered in %d stars' % (hold, len(v)))
            continue
        print('   %4.1f h: ' % hold + ', '.join('<=%.2f%%: %d (%.0f%%; 95%% upper limit on the fraction of stars %.2f%%)' % (t / 1e4, (v <= t).sum(), 100 * (v <= t).mean(), 100 * 2.996 / max((v <= t).sum(), 1)) for t in TAUS) + ' of %d' % len(v))
    # what the stars do after their large flares
    ex = {k: np.array([f(r[k]) for r in summ if r['id'] in searched and r.get(k) not in (None, '')]) for k in ('excess_05_2h_ppm', 'excess_2_4h_ppm', 'excess_3_8h_ppm', 'excess_8_12h_ppm')}
    for k, v in ex.items():
        print('%s: n=%d median %+.0f ppm, positive in %.0f%%, 90%% below %.0f' % (k, len(v), np.median(v), 100 * (v > 0).mean(), np.percentile(v, 90)))

print('=' * 20, 'chance check (extra/luck_check.py)')
for p in sorted(glob.glob(os.path.join(FS, 'out_luck', '*.json')) + glob.glob(os.path.join(FS, 'out_luck', 'dump', '*.json'))):
    r = json.load(open(p))
    tag = os.path.relpath(p, os.path.join(FS, 'out_luck'))
    if 'windows' in r:
        for w, v in r['windows'].items():
            print('%s %s: score %.2f | sims %d: median %.2f, 99%% %.2f, max %.2f | >= threshold %.2f: %d (all checks %d) | >= observed: %d (all checks %d) | fade fit %s'
                  % (tag, w, v['score'], r['nsim'], v['sim_score_percentiles']['50'], v['sim_score_percentiles']['99'], v['sim_score_max'], r['threshold'],
                     v['n_above_threshold'], v['n_above_threshold_all_checks'], v['n_at_least_observed'], v['n_at_least_observed_all_checks'], {k: round(x, 6) for k, x in v['fade_fit'].items()}))
        if 'leave_one_out' in r:
            l = r['leave_one_out']
            vs = {x: l['verdicts'].count(x) for x in sorted(set(l['verdicts']))}
            print('   leave one out (%d flares): scores %.2f to %.2f, sorted %s; verdicts %s; ends %s' % (l['n_flares'], min(l['scores']), max(l['scores']), sorted(l['scores']), vs, sorted(set(l['ends_h']))))
            b = r['bootstrap']
            print('   bootstrap (%d): score percentiles %s; above threshold %.1f%%; verdicts %s; same end %.0f%%; step ppm %s' % (b['n'], b['score_percentiles'], 100 * b['share_above_threshold'], b['verdicts'], 100 * b['share_same_end'], b['step_ppm_percentiles']))
    else:
        print('%s: %d stars x %d sims, jitter %g, scatter %g, threshold %.2f, draws %d' % (tag, r['stars'], r['nsim'], r['jitter'], r['scatter'], r['threshold'], r['draws']))
        print('   score percentiles %s max %.2f; highest per simulated search (5/50/95%%) %s' % (r['score_percentiles'], r['score_max'], r['highest_score_per_search_percentiles']))
        for k in sorted(k for k in r if k.startswith('threshold_')):
            print('   %s: %s' % (k, r[k]))

# ---------------------------------------------------------------- extra counts for the text
print('=' * 20, 'extra')
num = lambda v: float(v) if v not in ('', None) else np.nan
cat = os.path.join(FS, 'data_catalogs')
teff = {}
p = os.path.join(cat, 'yang_2023', 'stars.tsv')
if os.path.exists(p):
    for l in open(p):
        k, t, r = l.rstrip('\n').split('\t')
        teff[k] = num(t)
    p = os.path.join(cat, 'seli_2025', 'Table2_flaring_star_catalog.csv')
    for r in csv.DictReader(open(p, newline='')):
        if not np.isfinite(teff.get(r['TIC'], np.nan)) and r['Teff']:
            teff[r['TIC']] = num(r['Teff'])
    p = os.path.join(cat, 'lin_2024', 'table10.tsv')
    for l in open(p):
        q = l.rstrip('\n').split('\t')
        if len(q) >= 2 and q[0].strip().isdigit() and not np.isfinite(teff.get(q[0].strip(), np.nan)):
            teff[q[0].strip()] = num(q[1].strip())
    rows = list(csv.DictReader(open(os.path.join(FS, 'out_v3', 'stage2.csv'))))
    T = np.array([teff.get(r['id'], np.nan) for r in rows])
    print('TESS searched stars by catalogue temperature: <4000 K %d (%.0f%%); 4000-5000 K %d; 5000-6500 K %d; >=6500 K %d; unknown %d'
          % ((T < 4000).sum(), 100 * (T < 4000).mean(), ((T >= 4000) & (T < 5000)).sum(), ((T >= 5000) & (T < 6500)).sum(), (T >= 6500).sum(), (~np.isfinite(T)).sum()))
    for sid in ('176980970', '420113351', '270491761', '159510452'):
        print('   TIC %s: catalogue Teff %s' % (sid, teff.get(sid)))
# stars with stacks, not left out, but not in the search table
summ = list(csv.DictReader(open(os.path.join(FS, 'out_v3', 'summary.csv'))))
skip = ids(os.path.join(FS, 'out_v3', 'left_out.txt'))
inrows = {r['id'] for r in csv.DictReader(open(os.path.join(FS, 'out_v3', 'stage2.csv')))}
miss = [r for r in summ if (r.get('n_short') not in (None, '') or r.get('n_long') not in (None, '')) and r['id'] not in skip and r['id'] not in inrows]
print('TESS stars with stacks, kept, but without a score: %s' % [(r['id'], r['n_short'], r['n_long'], r['n_flares']) for r in miss])
# does the excess grow with flare energy? slope of the 2-4 h excess against log energy, per star (stage 1 summary numbers)
for name, d in (('TESS', 'out_v3'), ('Kepler', 'out_kepler')):
    rows = {r['id'] for r in csv.DictReader(open(os.path.join(FS, d, 'stage2.csv')))}
    pos = tot = sig = 0
    for sid in rows:
        try:
            m = json.load(open(os.path.join(FS, d, '%s_%s.json' % (name.lower(), sid))))
        except Exception:
            continue
        for r in m.get('results', []):
            if r['cls'] == m.get('cls') and r['win'] == 'short':
                for st in r['stats']:
                    if (st['a'], st['b']) == (2, 4) and st.get('slope_ppm_per_dex') is not None and np.isfinite(st['slope_ppm_per_dex']):
                        tot += 1; pos += st['slope_ppm_per_dex'] > 0
                        sig += st['slope_ppm_per_dex'] > 2 * st['slope_se_ppm_per_dex']
    print('%s: excess at 2-4 h rises with flare energy in %d of %d stars (%.0f%%); by more than twice its error in %d (%.0f%%)' % (name, pos, tot, 100 * pos / max(tot, 1), sig, 100 * sig / max(tot, 1)))

# ---------------------------------------------------------------- attenuation, inverted test by temperature, infrared
recs = []
for sid in {r['id'] for r in csv.DictReader(open(os.path.join(FS, 'out_v3', 'stage2.csv')))}:
    try:
        m = json.load(open(os.path.join(FS, 'out_v3', 'tess_%s.json' % sid)))
    except Exception:
        continue
    recs += [r['rec'] for r in m.get('results', []) if r['cls'] == m.get('cls') and r.get('rec') is not None]
recs = np.array(recs)
print('TESS attenuation factor (surviving share of an injected step): n=%d median %.3f, 10th percentile %.3f, share at the lower clip 0.3: %.1f%%' % (len(recs), np.median(recs), np.percentile(recs, 10), 100 * (recs <= 0.3).mean()))
dips = {r['id']: float(r['dips_per_flare']) for r in csv.DictReader(open(os.path.join(FS, 'out_v3', 'dips.csv'))) if r.get('dips_per_flare') not in (None, '')}
wc = [r['id'] for r in summ if (r.get('n_short') not in (None, '') or r.get('n_long') not in (None, ''))]
hot = ids(os.path.join(FS, 'out_v3', 'hot_stars.txt'))
if teff:
    for lab, sel in (('all with stacks, not hot', lambda t: True), ('< 4000 K', lambda t: t < 4000), ('4000-6500 K', lambda t: 4000 <= t < 6500)):
        s = [i for i in wc if i not in hot and i in dips and (lab.startswith('all') or (np.isfinite(teff.get(i, np.nan)) and sel(teff[i])))]
        bad = sum(1 for i in s if dips[i] >= 0.3)
        print('inverted test, %s: %d of %d fail (%.0f%%)' % (lab, bad, len(s), 100 * bad / max(len(s), 1)))

def planck_ratio(lam_um, t1, t2):
    """B_lambda(t1) / B_lambda(t2)."""
    x1, x2 = 14387.77 / (lam_um * t1), 14387.77 / (lam_um * t2)
    return np.expm1(x2) / np.expm1(x1)

def ir_excess(f, tstar, tc, lam_um):
    """Thermal emission of a swarm that takes a share f of the star's output in all directions and re-radiates it
    as a blackbody at tc, as a share of the star's own (blackbody) flux at wavelength lam_um."""
    return f * planck_ratio(lam_um, tc, tstar) * (tstar / tc) ** 4

tex = []
for name, key, f_, ts in (('TIC 176980970', 'tic', 0.001258, 3257.0), ('KIC 6219880', 'kic', 0.000167, 5965.0)):
    for lam in (4.6, 12.0):
        v = [100 * ir_excess(f_, ts, tc, lam) for tc in (300.0, 600.0, 1000.0)]
        print('%s, f=%.4f%%: swarm emission / stellar flux at %.1f um for 300, 600, 1000 K: %.3f%%, %.3f%%, %.3f%%' % (name, 100 * f_, lam, *v))
        if lam == 12.0:
            fmt = lambda x: ('%.0f' % x) if x >= 9.5 else ('%.1f' % x)
            tex += ['\\newcommand{\\IR%s%s}{%s\\%%}' % (key, lab, fmt(x)) for lab, x in zip(('Cold', 'Mid', 'Hot'), v)]
print('blue/red contrast of a hot source on a 3257 K photosphere (450 nm against 800 nm): 6000 K x%.1f, 10000 K x%.1f' % (planck_ratio(0.45, 6000, 3257) / planck_ratio(0.8, 6000, 3257), planck_ratio(0.45, 10000, 3257) / planck_ratio(0.8, 10000, 3257)))
for name, R_km, f_ in (('TIC 176980970', 0.42 * 695700.0, 0.001258), ('KIC 6219880', 1.25 * 695700.0, 0.000167)):
    print('%s: R = %.0f km; area in front %.3g km^2 (%.2f Earth surfaces)' % (name, R_km, f_ * np.pi * R_km ** 2, f_ * np.pi * R_km ** 2 / 5.101e8))
for name, ts, R_km in (('TIC 176980970', 3257.0, 0.42 * 695700.0), ('KIC 6219880', 5965.0, 1.25 * 695700.0)):
    print('%s: flat-sheet distance for 1000, 600, 300 K: %s million km' % (name, ', '.join('%.1f' % (R_km * (ts / (tc * 2 ** 0.25)) ** 2 / 1e6) for tc in (1000.0, 600.0, 300.0))))

# ---------------------------------------------------------------- the simulated searches in detail
print('=' * 20, 'simulated searches in detail')
ALL = 31
POP = {}
for name, tag, d, zobs_list in (('TESS', 'tess', 'out_v3', [('176980970', 7.92), ('420113351', 8.19)]), ('Kepler', 'kepler', 'out_kepler', [('6219880', 6.11), ('6290811', 6.03)])):
    for jit, sc in ((0.25, 0), (0.25, 0.5), (0, 0)):
        p = os.path.join(FS, 'out_luck', '%s_jitter%g_scatter%g.npz' % (tag, jit, sc))
        if not os.path.exists(p):
            print('%s jitter %g scatter %g: not there yet' % (name, jit, sc))
            continue
        dz = np.load(p)
        Z, F, sid = dz['z'], dz['flags'], [str(x) for x in dz['ids']]
        rows = list(csv.DictReader(open(os.path.join(FS, d, 'stage2.csv'))))
        zc = np.array([f(r[k]) for r in rows for k in ('zc_short', 'zc_long') if r.get(k)])
        thr = max(5.0, zc.max() + 0.5)
        have = np.isfinite(Z)
        cand = (Z >= thr) & (F == ALL) & have                       # star x window x search
        star_c = cand.any(1)                                        # star x search
        per = star_c.sum(0)
        nsim = Z.shape[2]
        print('%s jitter %g scatter %g: %d stars, %d searches, threshold %.2f' % (name, jit, sc, have.any((1, 2)).sum(), nsim, thr))
        print('   stars meeting all conditions per search: mean %.2f (error %.2f), median %d; searches with none %.1f%%, one or more %.1f%%, two or more %.1f%%, three or more %.1f%%'
              % (per.mean(), per.std() / np.sqrt(nsim), np.median(per), 100 * (per == 0).mean(), 100 * (per >= 1).mean(), 100 * (per >= 2).mean(), 100 * (per >= 3).mean()))
        above = ((Z >= thr) & have).any(1).sum(0)
        print('   stars above the threshold per search (any verdict): mean %.1f, 5th-95th percentile %d-%d' % (above.mean(), np.percentile(above, 5), np.percentile(above, 95)))
        zmax_c = np.where(cand, Z, -np.inf).max((0, 1))
        for sname, zo in zobs_list:
            print('   searches with a star that meets all conditions at z >= %.2f (as %s): %.1f%%' % (zo, sname, 100 * (zmax_c >= zo).mean()))
        rate = star_c.mean(1)
        order = np.argsort(-rate)
        tot = rate.sum()
        print('   share of the false candidates from the 10, 50, 200 stars that give most: %.0f%%, %.0f%%, %.0f%%; stars that ever give one: %d'
              % (100 * rate[order[:10]].sum() / tot, 100 * rate[order[:50]].sum() / tot, 100 * rate[order[:200]].sum() / tot, (rate > 0).sum()))
        print('   simulated z percentiles 50/90/99/99.9: %s' % np.round(np.nanpercentile(Z, [50, 90, 99, 99.9]), 2))
        for sname, zo in zobs_list:
            if sname in sid:
                i = sid.index(sname)
                print('   %s in these searches: meets all conditions in %d of %d' % (sname, star_c[i].sum(), nsim))
        zmax_f = np.where(np.isfinite(zmax_c), zmax_c, -9.0)
        print('   threshold at which a star meets all conditions by chance in 5%% of searches: %.1f; in 1%%: %.1f' % (np.percentile(zmax_f, 95), np.percentile(zmax_f, 99)))
        POP[(tag, jit, sc)] = dict(mean=float(per.mean()), one=float((per >= 1).mean()), above=float(above.mean()), pobs=float((zmax_c >= zobs_list[0][1]).mean()), thr5=float(np.percentile(zmax_f, 95)),
                                   zmed=float(np.nanpercentile(Z, 50)), z99=float(np.nanpercentile(Z, 99)), top50=float(rate[order[:50]].sum() / tot))

# ---------------------------------------------------------------- macros for the paper
def g(tag, jit, sc, key):
    return POP.get((tag, jit, sc), {}).get(key)

one_dec = lambda v: '\\textbf{??}' if v is None else '%.1f' % v
two_dec = lambda v: '\\textbf{??}' if v is None else ('%.1f' % v if v >= 0.95 else '%.2f' % v)
pct = lambda v: '\\textbf{??}' if v is None else '%.0f\\%%' % (100 * v)
whole = lambda v: '\\textbf{??}' if v is None else '%.0f' % v
for cap, tag in (('Tess', 'tess'), ('Kep', 'kepler')):
    tex += ['\\newcommand{\\Nfp%s}{%s}' % (cap, two_dec(g(tag, 0.25, 0, 'mean'))), '\\newcommand{\\Pone%s}{%s}' % (cap, pct(g(tag, 0.25, 0, 'one'))),
            '\\newcommand{\\Pobs%s}{%s}' % (cap, pct(g(tag, 0.25, 0, 'pobs'))), '\\newcommand{\\Nabove%s}{%s}' % (cap, one_dec(g(tag, 0.25, 0, 'above'))),
            '\\newcommand{\\ThrFive%s}{%s}' % (cap, one_dec(g(tag, 0.25, 0, 'thr5'))),
            '\\newcommand{\\Zsim%sMed}{%s}' % (cap, one_dec(g(tag, 0.25, 0, 'zmed'))), '\\newcommand{\\Zsim%sNN}{%s}' % (cap, one_dec(g(tag, 0.25, 0, 'z99'))),
            '\\newcommand{\\Ptop%s}{%s}' % (cap, pct(g(tag, 0.25, 0, 'top50'))),
            '\\newcommand{\\Nfp%sGrid}{%s}' % (cap, two_dec(g(tag, 0, 0, 'mean'))), '\\newcommand{\\Nfp%sScat}{%s}' % (cap, two_dec(g(tag, 0.25, 0.5, 'mean')))]
# the two stars: all simulations of the main kind (time scales off the grid, no scatter), added up over the runs with different seeds
def star_total(sid):
    n = cand = obs = 0
    files = [os.path.join(FS, 'out_luck', 'star_%s_main.json' % sid), os.path.join(FS, 'out_luck', 'star_%s_jitter0.25_scatter0.json' % sid)]
    files = files[:1] if os.path.exists(files[0]) else files[1:]
    files += sorted(glob.glob(os.path.join(FS, 'out_luck', '*', 'star_%s_jitter0.25_scatter0.json' % sid)))
    for q in files:
        if os.path.exists(q):
            r = json.load(open(q))
            w = r['windows']['long']
            n += r['nsim']; cand += w['n_above_threshold_all_checks']; obs += w['n_at_least_observed_all_checks']
            print('   %s: %d sims, %d meet all conditions, %d of them at least as high as observed' % (os.path.relpath(q, FS), r['nsim'], w['n_above_threshold_all_checks'], w['n_at_least_observed_all_checks']))
    return n, cand, obs

def sci(v):
    if v <= 0:
        return '0'
    e = int(np.floor(np.log10(v)))
    m = v / 10 ** e
    return ('%.1f\\times10^{%d}' % (m, e)) if round(m, 1) != round(m) else ('%.0f\\times10^{%d}' % (m, e))

print('TIC 176980970, fitted decay + noise:')
n1, c1, o1 = star_total('176980970')
print('KIC 6219880, fitted decay + noise:')
n2, c2, o2 = star_total('6219880')
print('TIC 176980970: %d sims; meet all conditions %d (%.2e); with z at least as observed %d (%.2e); times 2009 testable stars: %.3f' % (n1, c1, c1 / n1, o1, o1 / max(n1, 1), 1 - (1 - o1 / n1) ** 2009))
print('KIC 6219880: %d sims; meet all conditions %d (%.2e); with z at least as observed %d (%.2e); times 1865 testable stars: %.3f' % (n2, c2, c2 / n2, o2, o2 / max(n2, 1), 1 - (1 - o2 / n2) ** 1865))
from scipy.stats import chi2 as _chi2
lo1, hi1 = 0.5 * _chi2.ppf(0.025, 2 * o1) / n1, 0.5 * _chi2.ppf(0.975, 2 * o1 + 2) / n1
print('TIC 176980970: probability at the observed z with all conditions %.2e, 95%% interval %.2e to %.2e' % (o1 / n1, lo1, hi1))
for ntr, lab in ((2009, 'testable stars'), (3623, 'testable star-window combinations')):
    print('   times %d %s: %.1f%% (interval %.1f%% to %.1f%%)' % (ntr, lab, 100 * (1 - (1 - o1 / n1) ** ntr), 100 * (1 - (1 - lo1) ** ntr), 100 * (1 - (1 - hi1) ** ntr)))
tex += ['\\newcommand{\\TicObsLo}{%.1f}' % (lo1 * 1e5), '\\newcommand{\\TicObsHi}{%.1f}' % (hi1 * 1e5),
        '\\newcommand{\\TicGlobLo}{%.0f}' % (100 * (1 - (1 - o1 / n1) ** 2009)), '\\newcommand{\\TicGlobHi}{%.0f}' % (100 * (1 - (1 - o1 / n1) ** 3623))]
tex += ['\\newcommand{\\TicSimN}{%s}' % format(n1, ','), '\\newcommand{\\TicCandN}{%d}' % c1, '\\newcommand{\\TicObsN}{%d}' % o1,
        '\\newcommand{\\TicCandP}{$%s$}' % sci(c1 / n1), '\\newcommand{\\TicObsP}{$%s$}' % sci(o1 / n1),
        '\\newcommand{\\TicGlobP}{%.0f\\%%}' % (100 * (1 - (1 - o1 / n1) ** 2009))]
a_, b_ = g('tess', 0.25, 0, 'mean'), g('kepler', 0.25, 0, 'mean')
tex += ['\\newcommand{\\NfpAll}{%s}' % ('\\textbf{??}' if a_ is None or b_ is None else '%.0f' % round(a_ + b_))]
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'numbers_luck.tex'), 'w').write('% written by paper_numbers.py\n' + '\n'.join(tex) + '\n')
print('wrote numbers_luck.tex')

# ---------------------------------------------------------------- TIC 176980970: within its 14 large flares
print('=' * 20, 'TIC 176980970, within the 14 large flares (3 to 7.5 h after the peak)')
import sys
sys.path.insert(0, FS)
import flarestack as fs, afterglow as ag
z, meta, rec = ag.load(os.path.join(FS, 'out_v3', 'tess_176980970.npz'))
tl = fs.lags(fs.WINDOWS['long'])
sel = (tl > 3.0) & (tl <= 7.5)
R, N, ed = z['long_resid'].astype(float), fs.unpack(z['long_null']), z['long_ed_s'].astype(float)
e = np.array([np.nanmean(x[sel]) for x in R]) * 1e6
nn = np.array([np.nanmean(x[sel]) for x in N if np.isfinite(x[sel]).mean() > 0.6]) * 1e6
s1 = float(np.std(nn))
print('one flare is good to %.0f ppm (%d flare-free stacks); mean %.0f +- %.0f ppm; scatter between flares %.0f ppm; positive in %d of %d' % (s1, len(nn), e.mean(), s1 / np.sqrt(len(e)), e.std(ddof=1), (e > 0).sum(), len(e)))
print('equivalent durations: %.0f to %.0f s' % (ed.min(), ed.max()))
for lab, shape in (('constant', np.ones(len(e))), ('ED^0.5', ed ** 0.5), ('ED^0.75', ed ** 0.75), ('ED^1', ed)):
    k = (e * shape).sum() / (shape ** 2).sum()
    print('   %-9s chi-square %.1f (13 degrees of freedom)' % (lab, (((e - k * shape) / s1) ** 2).sum()))
print('   nothing   chi-square %.1f (14)' % ((e / s1) ** 2).sum())
x = np.log10(ed)
slope = ((x - x.mean()) * e).sum() / ((x - x.mean()) ** 2).sum()
print('slope against log10 ED: %.0f +- %.0f ppm per dex' % (slope, s1 / np.sqrt(((x - x.mean()) ** 2).sum())))
loo = json.load(open(os.path.join(FS, 'out_luck', 'star_176980970_main.json')))['leave_one_out']
order = np.argsort(ed)
half = len(order) // 2
keep = lambda idx: sum(1 for i in idx if loo['verdicts'][i] == 'candidate')
print('leave one out: still meets all conditions when one of the smaller %d is left out: %d; one of the larger %d: %d' % (half, keep(order[:half]), len(order) - half, keep(order[half:])))

# ---------------------------------------------------------------- the repaired search (afterglow.py with FLARESTACK_REPAIR=1)
print('=' * 20, 'the repaired search: steadier calibration, halves at one end, half turns rejected, threshold from simulated decays')
THR_R = {'tess': 9.2, 'kepler': 8.3}
REP = {}
for name, tag, d in (('TESS', 'tess', 'out_v3'), ('Kepler', 'kepler', 'out_kepler')):
    pt = os.path.join(FS, d, 'stage2_repaired.csv')
    pn = os.path.join(FS, 'out_luck', 'repaired', '%s_jitter0.25_scatter0.npz' % tag)
    if not (os.path.exists(pt) and os.path.exists(pn)):
        print(name, 'not there yet')
        continue
    rows = list(csv.DictReader(open(pt)))
    thr = THR_R[tag]
    zc = np.array([f(r[k]) for r in rows for k in ('zc_short', 'zc_long') if r.get(k)])
    zo = np.array([f(r[k]) for r in rows for k in ('z_short', 'z_long') if r.get(k)])
    print('-' * 8, name, '%d stars; threshold %.1f' % (len(rows), thr))
    print('flare-free controls: %d; percentiles 50/90/99 %s; highest %.2f (a threshold half a point above it would be %.2f)' % (len(zc), np.round(np.percentile(zc, [50, 90, 99]), 2), zc.max(), zc.max() + 0.5))
    print('real stacks: %d; percentiles 50/90/99/100 %s' % (len(zo), np.round(np.percentile(zo, [50, 90, 99, 100]), 2)))
    high = [r for r in rows if max(f(r.get('z_short'), -9), f(r.get('z_long'), -9)) >= thr]
    print('stars above the threshold: %d; candidates: %d' % (len(high), sum(1 for r in rows if r['candidate'])))
    for r in sorted(high, key=lambda r: -max(f(r.get('z_short'), -9), f(r.get('z_long'), -9))):
        w = 'short' if f(r.get('z_short'), -9) >= f(r.get('z_long'), -9) else 'long'
        print('   %s %-10s %s z %.2f, %s ppm until %s h, %s flares, rotation %s h, level %s, halves by energy %s / %s ppm -> %s'
              % (name, r['id'], w, f(r['z_' + w]), r['step_%s_ppm' % w], r['end_%s_h' % w], r['n_' + w], r.get('rot_h') or '-', r.get('level_' + w) or '-', r.get('step_small_%s_ppm' % w) or '-', r.get('step_big_%s_ppm' % w) or '-', r['verdict_' + w]))
    for sid in (('176980970', '420113351') if tag == 'tess' else ('6219880', '6290811')):
        r = [x for x in rows if x['id'] == sid][0]
        print('   earlier flagged %s: z_long %.2f, verdict at this threshold: %s; same every time %s; repeatable %s; end %s h; rotation %s h'
              % (sid, f(r['z_long']), r['verdict_long'], r.get('same_every_time_long'), r.get('repeatable_long'), r['end_long_h'], r.get('rot_h')))
    print('recovery (stars in which an injected plateau meets all five conditions):')
    rec_tab = {}
    for hold in (1.5, 2.0, 2.5, 3.0, 4.0, 6.0, 8.0, 10.0):
        w = 'short' if hold <= 3 else 'long'
        v = np.array([f(r.get('found_%gh_ppm' % hold), np.inf) for r in rows if int(r.get('n_' + w) or 0) >= HALF_MIN and r.get('verdict_' + w) != 'candidate'])
        rec_tab[hold] = [(v <= t_).sum() for t_ in TAUS] + [len(v)]
        print('   %4.1f h: %s of %d  | 95%% limits (3.0/N): %s' % (hold, ' '.join('%5d' % x for x in rec_tab[hold][:-1]), len(v), ' '.join('%.2f%%' % (100 * 2.996 / max(x, 1)) for x in rec_tab[hold][:-1])))
    dz = np.load(pn)
    Z, F = dz['z'], dz['flags']
    have = np.isfinite(Z)
    ok = have & (F == 31)
    zmax = np.where(ok, Z, -np.inf).max((0, 1)); zmax = np.where(np.isfinite(zmax), zmax, -9.0)
    print('simulated decays (repaired conditions): z percentiles 50/90/99 %s' % np.round(np.nanpercentile(Z, [50, 90, 99]), 2))
    for T in (zc.max() + 0.5, 6.0, 7.0, 8.0, thr):
        per = ((Z >= T) & ok).any(1).sum(0)
        print('   threshold %.2f: stars meeting all conditions per simulated search %.3f; searches with one or more %.1f%%' % (T, per.mean(), 100 * (per >= 1).mean()))
    print('   threshold at which 5%% of simulated searches contain a star meeting all conditions: %.2f' % np.percentile(zmax, 95))
    per0 = ((Z >= zc.max() + 0.5) & ok).any(1).sum(0)
    REP[tag] = dict(thr=thr, zcmax=float(zc.max()), nfp_ff=float(per0.mean()), one_ff=float((per0 >= 1).mean()), nabove=len(high), rec=rec_tab,
                    zo=np.percentile(zo, [50, 99, 100]), zc=np.percentile(zc, [50, 99]), zs=np.nanpercentile(Z, [50, 99]))

# ---------------------------------------------------------------- the infrared test (Section 7): numbers written by flarestack/extra/infrared_flares.py
# and infrared_vs_visible.py into infrared_stack.json and infrared_vs_visible.json, and the predictions of Equations (6) to (8)
import json
_here = os.path.dirname(os.path.abspath(__file__))
print('\nTHE INFRARED TEST (Section 7)')
for lam in (3.4, 4.6, 12.0, 21.0):
    cells = []
    for tc in (1000.0, 600.0, 300.0):
        gsh = 100 * ir_excess(0.001258, 3257.0, tc, lam); dist = (3257.0 / (tc * 2 ** 0.25)) ** 2; gbelt = gsh * (4 / np.pi) / dist
        cells.append('%d K: all directions %+.2f%%, belt in its plane %+.2f%%' % (tc, 0.1258 - gsh, 0.1258 - gbelt))
    print('net change at %4.1f um, f = 0.1258%%, star of 3257 K | %s' % (lam, ' | '.join(cells)))
if os.path.exists(os.path.join(_here, 'infrared_stack.json')):
    st = json.load(open(os.path.join(_here, 'infrared_stack.json')))
    for key in ('TESS stars|3.4', 'TESS stars|4.6', 'Kepler stars|3.4', 'Kepler stars|4.6'):
        for r in st[key]:
            print('%-18s %-32s %5d exposures %4d flares %4d stars | mean %+.2f +- %.2f%% | minus before %+.2f +- %.2f%% | random placements below: %.0f%%'
                  % (key, r['window'], r['exposures'], r['flares'], r['stars'], r['mean'], r['mean_err'], r['diff'], r['diff_err'], 100 * r['made_up_below']))
    d = [r for r in st['TESS stars|4.6'] if r['window'] == '4 to 8 h after'][0]
    lim = -(d['diff'] - 2 * d['diff_err'])
    print('largest mean drop allowed at 4-8 h, 4.6 um, two standard deviations: %.3f%%; share of stars with a swarm that drops by 0.84%% (600 K) or 0.92%% (1000 K): %.0f%%, %.0f%%' % (lim, 100 * lim / 0.839, 100 * lim / 0.920))
if os.path.exists(os.path.join(_here, 'infrared_vs_visible.json')):
    vv = json.load(open(os.path.join(_here, 'infrared_vs_visible.json')))
    print('infrared share of a flare\'s visible rise, star of 3445 K (3.4 and 4.6 um): ' + '; '.join('%s K: %.2f, %.2f' % (k, v[0], v[1]) for k, v in vv['share_middle_star'].items()))
    for band in ('3.4', '4.6'):
        w = [r for r in vv[band]['windows'] if r['window'] == '0 to 1 h'][0]
        print('first hour at %s um: visible rise %.2f%%, infrared rise %.2f +- %.2f%% (share %.2f); expected for 10,000, 6,000, 5,300 K: %.2f, %.2f, %.2f%%; seen/expected %.1f, %.1f, %.1f'
              % (band, w['visible'], w['seen'], w['seen_err'], w['seen'] / w['visible'], *w['expected'], *[w['seen'] / x for x in w['expected']]))
        for r in vv[band]['bins']:
            print('   visible %-10s %4d exposures: infrared %+.2f +- %.2f%%' % (r['label'], r['exposures'], r['seen'], r['seen_err']))
