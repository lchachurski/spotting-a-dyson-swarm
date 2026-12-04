#!/usr/bin/env python3
"""Figures of the paper. Saved records only, no download.

    ../../flarestack/.venv/bin/python make_figures.py          # all figures
    ../../flarestack/.venv/bin/python make_figures.py 3 5      # only some

Reads flarestack/out_v3 (TESS), flarestack/out_kepler (Kepler) and flarestack/out_luck (the simulations of
extra/luck_check.py). Colours are the first slots of a palette checked for colour-blind separation; every
series also carries a label or a legend entry.
"""
import csv, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
FS = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'flarestack')
sys.path.insert(0, FS)
os.environ['FLARESTACK_REPAIR'] = '1'            # the final search: afterglow.py with its three repairs (must be set before the import)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker
from matplotlib.patches import Circle, Rectangle
import flarestack as fs, afterglow as ag

BLUE, ORANGE, AQUA, VIOLET = '#257de0', '#f47230', '#00b894', '#6a4ce2'
RAMP = ['#84b9f3', '#519ced', '#2370cd', '#0e3d7e']                    # one hue, light to dark, for ordered series
INK, INK2, GRID, AXIS, BAND = '#191919', '#666666', '#e7e7e7', '#9a9a9a', '#ececec'
COL1, COL2 = 3.35, 7.0                                                 # column widths of the journal style, inches
plt.rcParams.update({
    'font.family': 'serif', 'font.serif': ['STIXGeneral', 'DejaVu Serif'], 'mathtext.fontset': 'stix', 'font.size': 8,
    'axes.labelsize': 8, 'axes.titlesize': 8, 'xtick.labelsize': 7.5, 'ytick.labelsize': 7.5, 'legend.fontsize': 7,
    'axes.edgecolor': AXIS, 'axes.linewidth': 0.6, 'axes.labelcolor': INK, 'text.color': INK, 'xtick.color': INK2, 'ytick.color': INK2,
    'xtick.major.width': 0.5, 'ytick.major.width': 0.5, 'xtick.major.size': 2.5, 'ytick.major.size': 2.5, 'xtick.direction': 'out', 'ytick.direction': 'out',
    'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False, 'pdf.fonttype': 42, 'savefig.bbox': 'tight', 'savefig.pad_inches': 0.02,
    'lines.linewidth': 1.2, 'axes.grid': False})
TESS, KEP, LUCK = os.path.join(FS, 'out_v3'), os.path.join(FS, 'out_kepler'), os.path.join(FS, 'out_luck')


def save(fig, name):
    fig.savefig(os.path.join(HERE, name + '.pdf'))
    fig.savefig(os.path.join(HERE, name + '.png'), dpi=200)
    plt.close(fig)
    print('wrote', name)


def table(out_dir):
    """The table of the final search and its threshold (set against simulated decays, see paper_numbers.py)."""
    rows = list(csv.DictReader(open(os.path.join(out_dir, 'stage2_repaired.csv'))))
    return rows, {TESS: 9.2, KEP: 8.3}[out_dir]


def star(path, w):
    """One star in one window set: the search's objects and the saved curves."""
    z, meta, rec = ag.load(path)
    row, groups = ag.search(z, meta, rec, ag.star_rng(meta))
    st = groups[w][0]
    return z, meta, row, st, z[w + '_resid'].astype(float), fs.unpack(z[w + '_null'])


def models(st):
    """Per-flare model curves of the fade alone and of the fade with a step, as the search fitted them."""
    _, _, _, (q, l, h, b4, q3, l3, b3) = st.fit(st.b_obs, st.yy)
    fade = b3[0] * st.C1[q3] + (b3[1] * st.S[:, None] + b3[2]) * st.E[l3][None, :]
    both = b4[0] * st.C1[q] + (b4[1] * st.S[:, None] + b4[2]) * st.E[l][None, :] + b4[3] * st.ST[h][None, :]
    return fade, both, float(st.cfg['ends'][h]), float(b4[3])


def coarse(t, R, N, m, extra=()):
    """Average over flares in bins m times wider. Returns bin times, mean, error of the mean from the no-flare
    curves, and the same averages of any model arrays in `extra` (taken where the data exist)."""
    k = np.rint(t / fs.BW_H).astype(int)
    g = np.floor(k / m).astype(int)
    out_t, mean, err, ex = [], [], [], [[] for _ in extra]
    for gi in np.unique(g):
        sel = g == gi
        per = np.array([np.nanmean(r[sel]) if np.isfinite(r[sel]).any() else np.nan for r in R])
        n = int(np.isfinite(per).sum())
        if n < max(3, 0.5 * len(R)):
            for e in ex:
                e.append(np.nan)
            out_t.append(t[sel].mean() + 0.5 * fs.BW_H); mean.append(np.nan); err.append(np.nan)
            continue
        pn = np.array([np.nanmean(r[sel]) if np.isfinite(r[sel]).any() else np.nan for r in N])
        out_t.append(t[sel].mean() + 0.5 * fs.BW_H); mean.append(np.nanmean(per)); err.append(np.nanstd(pn) / np.sqrt(n))
        for e, M in zip(ex, extra):
            pm = np.array([np.mean(M[i][sel & np.isfinite(R[i])]) if (sel & np.isfinite(R[i])).any() else np.nan for i in range(len(R))])
            e.append(np.nanmean(pm) if np.isfinite(pm).any() else np.nan)
    return np.array(out_t), np.array(mean), np.array(err), [np.array(e) for e in ex]


def shade_baseline(ax, W, y0, y1, label=True):
    for a, b in ((-W['pre'], -W['gap']), (W['wmax'], W['post'])):
        ax.axvspan(a, b, color=BAND, lw=0, zorder=0)
    if label:
        ax.text(-W['pre'] + 0.2, y1, 'baseline', va='top', ha='left', fontsize=6.5, color=INK2)
        ax.text(W['post'] - 0.2, y1, 'baseline', va='top', ha='right', fontsize=6.5, color=INK2)


# ---------------------------------------------------------------- figure 1: the prediction
def fig1():
    # (a) the geometry; (b) visible light; (c) the same hours in the mid-infrared, on the same time axis as (b)
    fig = plt.figure(figsize=(COL2, 3.75))
    gs = fig.add_gridspec(2, 2, width_ratios=[1.0, 1.25], wspace=0.2, hspace=0.3)
    a = fig.add_subplot(gs[:, 0]); b = fig.add_subplot(gs[0, 1]); c = fig.add_subplot(gs[1, 1], sharex=b)
    a.set_aspect('equal'); a.axis('off'); a.set_xlim(-1.3, 4.6); a.set_ylim(-1.95, 1.55)
    for x0, edge in ((0.0, False), (3.3, True)):
        a.add_patch(Circle((x0, 0), 1.0, fc='#f6dfa6', ec='#d9b65c', lw=0.6))
        for i, x in enumerate(np.linspace(-0.86, 0.86, 14)):
            for y in (-0.16, 0.0, 0.16):
                if x * x + y * y > 0.93 ** 2:
                    continue
                if edge:
                    a.plot([x0 + x, x0 + x], [y - 0.055, y + 0.055], color=INK, lw=0.5, solid_capstyle='butt')
                else:
                    a.add_patch(Rectangle((x0 + x - 0.045, y - 0.055), 0.09, 0.11, fc=INK, ec='none'))
    a.annotate('', xy=(2.12, 0), xytext=(1.18, 0), arrowprops=dict(arrowstyle='-|>', color=INK2, lw=0.8, mutation_scale=7))
    a.text(1.65, 0.14, 'large\nflare', ha='center', va='bottom', fontsize=7, color=INK2, linespacing=1.0)
    a.text(0.0, -1.2, 'collectors face the star:\na fraction $f$ of the\ndisk is covered', ha='center', va='top', fontsize=7)
    a.text(3.3, -1.2, 'collectors edge-on:\nthe disk is uncovered', ha='center', va='top', fontsize=7)
    a.text(-1.25, 1.55, '(a)', ha='left', va='top', fontsize=8)
    TEND = 7.0
    t = np.linspace(0.02, 12, 600)
    step = np.where(t < TEND, 1.0, 0.0)
    guide = dict(color=AXIS, lw=0.5, ls=(0, (1, 2.5)), zorder=0)
    # (b) visible light: the ordinary decay, and the decay with a plateau of height f
    decay = 0.55 * np.exp(-t / 0.6) + 0.5 * np.exp(-t / 2.2)
    b.axhline(0, color=AXIS, lw=0.5)
    b.axvline(TEND, **guide)
    b.plot([-2, 0], [0, 0], color=INK2, lw=1.0)
    b.plot([0, 0], [0, 2.6], color=INK2, lw=1.0)
    b.plot(t, decay, color=ORANGE, lw=1.3)
    b.plot(t, decay + step, color=BLUE, lw=1.3)
    b.set_xlim(-2, 12); b.set_ylim(-0.35, 2.6)
    b.set_yticks([0, 1]); b.set_yticklabels(['0', '$f$'])
    b.set_ylabel('flux relative to\nthe pre-flare level', linespacing=1.05)
    b.set_xticks([0, TEND]); b.tick_params(labelbottom=False)
    b.annotate('', xy=(6.3, 1.02), xytext=(6.3, 0.03), arrowprops=dict(arrowstyle='<|-|>', color=INK2, lw=0.6, mutation_scale=6))
    b.text(7.5, 0.62, 'height $f$: the same after\nevery large flare', ha='left', va='center', fontsize=7)
    b.plot([6.4, 7.4], [0.55, 0.62], color=INK2, lw=0.4)
    b.text(7.15, 1.12, 'abrupt end', ha='left', va='bottom', fontsize=7)
    b.text(2.2, -0.08, 'ordinary flare decay', ha='left', va='top', fontsize=7, color=INK)
    b.plot([1.75, 2.15], [0.25, -0.1], color=ORANGE, lw=0.6)
    b.text(1.0, 2.05, 'decay plus a plateau', ha='left', va='bottom', fontsize=7, color=INK)
    b.plot([0.75, 0.98], [1.83, 2.07], color=BLUE, lw=0.6)
    b.text(-0.15, 2.5, 'flare\n(off scale)', ha='right', va='top', fontsize=6.5, color=INK2)
    b.text(0.0, 1.03, '(b) visible light', transform=b.transAxes, ha='left', va='bottom', fontsize=8)
    # (c) mid-infrared light: a flare adds light; a swarm that has turned intercepts less, cools and emits less until t_end
    glow = 0.30 * np.exp(-t / 0.6) + 0.14 * np.exp(-t / 2.2)
    c.axhline(0, color=AXIS, lw=0.5)
    c.axvline(TEND, **guide)
    c.plot([-2, 0], [0, 0], color=INK2, lw=1.0)
    c.plot([0, 0], [0, 0.8], color=INK2, lw=1.0)
    c.plot(t, glow, color=ORANGE, lw=1.3)
    c.plot(np.r_[0.0, t], np.r_[0.0, glow - step], color=BLUE, lw=1.3)        # the drop at the flare: the collectors turn within minutes
    c.set_ylim(-1.5, 1.0)
    c.set_yticks([0]); c.set_yticklabels(['0'])
    c.set_xlabel('time since the flare peak'); c.set_ylabel('flux relative to\nthe pre-flare level', linespacing=1.05)
    c.set_xticks([0, TEND]); c.set_xticklabels(['0', r'$t_{\rm end}$'])
    c.annotate('', xy=(6.3, -0.03), xytext=(6.3, -0.98), arrowprops=dict(arrowstyle='<|-|>', color=INK2, lw=0.6, mutation_scale=6))
    c.text(7.5, -0.5, "depth: the swarm's share of the\nlight at this wavelength, less $f$", ha='left', va='center', fontsize=7)
    c.plot([6.4, 7.4], [-0.55, -0.5], color=INK2, lw=0.4)
    c.text(7.15, -1.1, 'abrupt return', ha='left', va='top', fontsize=7)
    c.text(2.3, 0.52, 'ordinary flare: more infrared light', ha='left', va='bottom', fontsize=7, color=INK)
    c.plot([1.55, 2.25], [0.11, 0.55], color=ORANGE, lw=0.6)
    c.text(1.75, -0.4, 'collectors turned:\nless infrared light', ha='left', va='center', fontsize=7, color=INK)
    c.plot([1.2, 1.68], [-0.84, -0.47], color=BLUE, lw=0.6)
    c.text(0.0, 1.03, '(c) mid-infrared light', transform=c.transAxes, ha='left', va='bottom', fontsize=8)
    save(fig, 'fig1_prediction')


# ---------------------------------------------------------------- figure 2: the method on an ordinary star
def fig2():
    w, W = 'long', fs.WINDOWS['long']
    z, meta, row, st, R, N = star(os.path.join(TESS, 'tess_273589987.npz'), w)
    fade, both, end, tau = models(st)
    t = st.t
    fig, axes = plt.subplots(1, 2, figsize=(COL2, 2.35), sharey=True, gridspec_kw=dict(wspace=0.06))
    hold, ppm = 6.0, 1000.0
    c = 1e-6 * ppm * st.rec
    stp = ((t > 0) & (t < hold)).astype(float)[None, :]
    y2 = st.y + c * stp
    s2, end2, tau2, det2 = st.fit(st.rhs(y2), st.sumsq(y2))
    q, l, h, b4 = det2[0], det2[1], det2[2], det2[3]
    both2 = b4[0] * st.C1[q] + (b4[1] * st.S[:, None] + b4[2]) * st.E[l][None, :] + b4[3] * st.ST[h][None, :]
    z2 = (s2 - st.norm[0]) / st.norm[1]
    for ax, (Rk, mods, lab) in zip(axes, ((R, [(fade, ORANGE, 'fitted decay')], '(a) GJ 1243, %d large flares' % st.n),
                                           (R + c * stp, [(both2, BLUE, 'decay + plateau fit')], '(b) the same, with an injected plateau'))):
        tt, m, e, ex = coarse(t, Rk, N, 3, [M for M, _, _ in mods])
        shade_baseline(ax, W, -1500, 2350, label=ax is axes[0])
        ax.axhline(0, color=AXIS, lw=0.5, zorder=1)
        ax.errorbar(tt, 1e6 * m, 1e6 * e, fmt='o', ms=2.2, color=INK, ecolor=INK2, elinewidth=0.5, capsize=0, zorder=3, label='stacked data')
        for (M, col, name), y in zip(mods, ex):
            ok = (tt > 0) & np.isfinite(y)
            ax.plot(tt[ok], 1e6 * y[ok], color=col, lw=1.3, zorder=4, label=name)
        ax.set_xlim(-W['pre'], W['post']); ax.set_ylim(-1500, 2500)
        ax.set_xlabel('hours since the flare peak'); ax.set_title(lab, loc='left', fontsize=8)
        ax.legend(loc='upper right', bbox_to_anchor=(0.86, 0.9), handlelength=1.6)
    axes[0].set_ylabel('flux excess (ppm)')
    axes[1].annotate('injected: %.1f%% for %g hr\nrecovered: %.2f%% until %.1f hr, $z$ = %.1f' % (ppm / 1e4, hold, tau2 / st.rec * 100, end2, z2),
                     xy=(0.3, -1400), fontsize=6.5, color=INK2, va='bottom')
    print('  fig2: GJ 1243 TESS, n=%d, score %.2f; injected %.0f ppm x %g h -> step %.0f ppm to %.1f h, score %.2f' % (st.n, row['z_long'], ppm, hold, 1e6 * tau2 / st.rec, end2, z2))
    save(fig, 'fig2_method')


# ---------------------------------------------------------------- figure 3: sensitivity
def fig3():
    fig, axes = plt.subplots(1, 2, figsize=(COL2, 2.4), sharey=True, gridspec_kw=dict(wspace=0.06))
    grid = np.array(ag.TAUS, float)
    for ax, (out_dir, name) in zip(axes, ((TESS, 'TESS'), (KEP, 'Kepler'))):
        rows, thr = table(out_dir)
        for hold, col in zip((3.0, 4.0, 6.0, 10.0), RAMP):
            w = 'short' if hold <= 3 else 'long'
            v = np.array([float(r['found_%gh_ppm' % hold]) if r.get('found_%gh_ppm' % hold) else np.inf for r in rows
                          if r.get('n_' + w) and int(r['n_' + w]) >= ag.HALF_MIN and r.get('verdict_' + w) != 'candidate'])
            frac = np.array([(v <= g).mean() for g in grid])
            ax.plot(grid / 1e4, frac, color=col, lw=1.3, marker='o', ms=2.0, label='%g hr' % hold)
            print('  fig3 %s %4.1f h: n=%d; recovered at 0.05/0.1/0.2/0.5/1%%: %s' % (name, hold, len(v), ' '.join('%d' % (v <= g).sum() for g in (500, 1000, 2000, 5000, 10000))))
        ax.set_xscale('log'); ax.set_xlim(0.009, 2.4); ax.set_ylim(0, 1)
        ax.legend(loc='upper left', title='plateau duration', title_fontsize=7, handlelength=1.6)
        ax.set_xticks([0.01, 0.03, 0.1, 0.3, 1.0, 2.0]); ax.set_xticklabels(['0.01', '0.03', '0.1', '0.3', '1', '2'])
        ax.set_xlabel('height of the injected plateau (percent of the stellar flux)')
        ax.set_title('(%s) %s' % ('a' if name == 'TESS' else 'b', name), loc='left', fontsize=8)
        for yv in (0.25, 0.5, 0.75):
            ax.axhline(yv, color=GRID, lw=0.5, zorder=0)
    axes[0].set_ylabel('fraction of testable stars in which\nthe plateau meets all five conditions')
    save(fig, 'fig4_sensitivity')


# ---------------------------------------------------------------- figure 4: scores against the two null distributions
def fig4():
    fig, axes = plt.subplots(1, 2, figsize=(COL2, 2.5), sharey=True, gridspec_kw=dict(wspace=0.06))
    bins = np.arange(-3, 16.01, 0.5)
    for ax, (out_dir, name, tag, marks) in zip(axes, ((TESS, 'TESS', 'tess', [('176980970', 'TIC 176980970', False), ('420113351', 'TIC 420113351', False)]),
                                                     (KEP, 'Kepler', 'kepler', [('6219880', 'KIC 6219880', False), ('6290811', 'KIC 6290811', False)]))):
        rows, thr = table(out_dir)
        zo = np.array([float(r[k]) for r in rows for k in ('z_short', 'z_long') if r.get(k)])
        zc = np.array([float(r[k]) for r in rows for k in ('zc_short', 'zc_long') if r.get(k)])
        path = os.path.join(LUCK, 'repaired', '%s_jitter0.25_scatter0.npz' % tag)
        series = [(zc, AXIS, 'flare-free controls (%d)' % len(zc)), (zo, BLUE, 'real flare stacks (%d)' % len(zo))]
        if os.path.exists(path):
            zs = np.load(path)['z']
            zs = zs[np.isfinite(zs)]
            series.insert(1, (zs, ORANGE, 'simulated decays with noise'))
        for v, col, lab in series:
            hgt = np.histogram(np.clip(v, bins[0], bins[-1] - 1e-6), bins)[0] / len(v)
            ax.step(bins, np.r_[hgt, hgt[-1]], where='post', color=col, lw=1.2, label=lab)
        ax.axvline(thr, color=INK2, lw=0.7, ls=(0, (3, 2)), label='threshold %.2f' % thr)
        for (sid, lab, open_case), yy in zip(marks, (9e-3, 2.2e-3)):
            r = [r for r in rows if r['id'] == sid][0]
            zz = max(float(r.get('z_short') or -9), float(r.get('z_long') or -9))
            ax.plot([zz], [yy], marker='v', ms=4.5, mfc=INK if open_case else 'white', mec=INK, mew=0.7, ls='none', zorder=5)
            ax.text(zz + 0.35, yy, lab, fontsize=6.3, va='center', ha='left')
        ax.set_yscale('log'); ax.set_ylim(1e-5, 3.0); ax.set_xlim(-3, 16); ax.set_xticks([0, 5, 10, 15])
        ax.set_xlabel('test statistic $z$'); ax.set_title('(%s) %s' % ('a' if name == 'TESS' else 'b', name), loc='left', fontsize=8)
        ax.legend(loc='upper right', handlelength=1.6, frameon=True, framealpha=0.92, edgecolor='none', facecolor='white')
    axes[0].set_ylabel('fraction per 0.5 bin')
    save(fig, 'fig3_scores')


# ---------------------------------------------------------------- the stacks of single stars
def stack_panel(ax, path, w, m, ylim, title, marks=()):
    W = fs.WINDOWS[w]
    z, meta, row, st, R, N = star(path, w)
    fade, both, end, tau = models(st)
    tt, mean, err, (yf, yb) = coarse(st.t, R, N, m, [fade, both])
    shade_baseline(ax, W, ylim[0], ylim[1] * 0.97)
    ax.axhline(0, color=AXIS, lw=0.5, zorder=1)
    ok = (tt > 0) & np.isfinite(yf)
    ax.plot(tt[ok], 1e6 * yf[ok], color=ORANGE, lw=1.3, zorder=3, label='decay only')
    ax.plot(tt[ok], 1e6 * yb[ok], color=BLUE, lw=1.3, zorder=4, label='decay + plateau')
    ax.errorbar(tt, 1e6 * mean, 1e6 * err, fmt='o', ms=2.4, color=INK, ecolor=INK2, elinewidth=0.5, capsize=0, zorder=5, label='stack of %d flares' % st.n)
    for x, lab in marks:
        ax.plot([x, x], [ylim[0], ylim[0] + 0.07 * (ylim[1] - ylim[0])], color=INK2, lw=0.8)
        ax.text(x, ylim[0] + 0.085 * (ylim[1] - ylim[0]), lab, fontsize=6.3, color=INK2, ha='center', va='bottom')
    ax.set_xlim(-W['pre'], W['post']); ax.set_ylim(*ylim)
    ax.set_xlabel('hours since the flare peak'); ax.set_title(title, loc='left', fontsize=8)
    ax.legend(loc='upper right', bbox_to_anchor=(0.88, 0.93), handlelength=1.6)
    return z, row, st, R, N, end, tau


def fig5():
    """KIC 6219880: the stack, and its larger and smaller flares apart."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(COL2, 2.6), sharey=True, gridspec_kw=dict(wspace=0.06))
    z, row, st, R, N, end, tau = stack_panel(a, os.path.join(KEP, 'kepler_6219880.npz'), 'long', 1, (-330, 620), '(a) KIC 6219880, all 15 cataloged flares')
    a.set_ylabel('flux excess (ppm)')
    print('  KIC 6219880: z %.2f, plateau %.0f ppm to %.1f hr' % (row['z_long'], 1e6 * tau / st.rec, end))
    W = fs.WINDOWS['long']
    ed = z['long_ed_s']
    big = ed >= np.median(ed)
    shade_baseline(b, W, -330, 620 * 0.97, label=False)
    b.axhline(0, color=AXIS, lw=0.5, zorder=1)
    b.axvline(end, color=INK2, lw=0.7, ls=(0, (3, 2)))
    b.text(end + 0.25, 560, 'fitted end', fontsize=6.3, color=INK2, va='top')
    for sel, col, mk, lab, dx in ((big, BLUE, 'o', '%d larger flares' % big.sum(), -0.07), (~big, ORANGE, 's', '%d smaller flares' % (~big).sum(), 0.07)):
        tt, mean, err, _ = coarse(st.t, R[sel], N, 1)
        b.errorbar(tt + dx, 1e6 * mean, 1e6 * err, fmt=mk + '-', ms=2.6, lw=0.8, color=col, ecolor=col, elinewidth=0.5, capsize=0, label=lab)
    b.set_xlim(-W['pre'], W['post']); b.set_xlabel('hours since the flare peak')
    b.set_title('(b) larger and smaller flares apart', loc='left', fontsize=8)
    b.legend(loc='upper right', bbox_to_anchor=(0.88, 0.93), handlelength=1.6)
    save(fig, 'fig5_kic6219880')


def fig6():
    """Could a decaying tail do it by chance? The two stars simulated in depth."""
    fig, axes = plt.subplots(1, 2, figsize=(COL2, 2.4), sharey=True, gridspec_kw=dict(wspace=0.06))
    bins = np.arange(-3, 14.01, 0.5)
    for ax, (sid, name, out_dir) in zip(axes, (('176980970', 'TIC 176980970', TESS), ('6219880', 'KIC 6219880', KEP))):
        rows, thr = table(out_dir)
        r = [r for r in rows if r['id'] == sid][0]
        zobs = float(r['z_long'])
        for fn, col, lab in (('star_%s_nofade.npz' % sid, AXIS, 'flare-free stacks only'), (os.path.join('dump', 'star_%s_jitter0.25_scatter0.npz' % sid), ORANGE, 'fitted decay with noise')):
            p = os.path.join(LUCK, fn)
            if not os.path.exists(p):
                continue
            d = np.load(p)
            v, fl = d['long_z'], d['long_flags']
            hgt = np.histogram(np.clip(v, bins[0], bins[-1] - 1e-6), bins)[0] / len(v)
            ax.step(bins, np.r_[hgt, hgt[-1]], where='post', color=col, lw=1.2, label=lab)
            print('  %s %s: n=%d, above thr %d (all conditions %d), at least observed %d (all conditions %d)' % (name, lab, len(v), (v >= thr).sum(), ((v >= thr) & (fl == 31)).sum(), (v >= zobs).sum(), ((v >= zobs) & (fl == 31)).sum()))
        ax.axvline(thr, color=INK2, lw=0.7, ls=(0, (3, 2)), label='threshold %.2f' % thr)
        ax.axvline(zobs, color=INK, lw=1.0, label='published run %.2f' % zobs)
        ax.set_yscale('log'); ax.set_ylim(3e-5, 0.9); ax.set_xlim(-3, 14); ax.set_xticks([0, 5, 10])
        ax.set_xlabel('test statistic $z$ (long window)'); ax.set_title('(%s) %s' % ('a' if sid == '176980970' else 'b', name), loc='left', fontsize=8)
        ax.legend(loc='upper right', handlelength=1.6)
    axes[0].set_ylabel('fraction of 20,000 simulations per 0.5 bin')
    save(fig, 'fig6_chance')


def fig7():
    """TIC 176980970: the stack, and the hourly excess by flare size."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(COL2, 2.6), gridspec_kw=dict(width_ratios=[1.45, 1.0], wspace=0.24))
    z, row, st, R, N, end, tau = stack_panel(a, os.path.join(TESS, 'tess_176980970.npz'), 'long', 3, (-2400, 5200), '(a) TIC 176980970, the 14 largest isolated flares',
                                             marks=((0.5 * 14.68, 'half a rotation'), (14.68, 'one rotation')))
    a.set_ylabel('flux excess (ppm)')
    print('  TIC 176980970: z %.2f, plateau %.0f ppm to %.1f hr' % (row['z_long'], 1e6 * tau / st.rec, end))
    # (b) hour by hour for three groups of flares by size: the numbers of vet.py, as written up in
    # notes/idea-1-flare-reflex/test-03-three-flagged-stars.md, section 5.3 (python vet.py out_v2 --id 176980970)
    hours = np.arange(1.5, 12, 1.0)
    groups = [('14 largest', BLUE, 570, [2998, 2236, 1303, 1356, 1596, 1497, 85, -366, -350, -373, -396]),
              ('17 middle', ORANGE, 520, [1751, 734, 258, 408, -74, -131, -245, -91, 579, -393, 605]),
              ('25 smallest', AQUA, 430, [692, 198, 29, -76, 586, -112, 85, 542, 653, 327, 152])]
    b.axhline(0, color=AXIS, lw=0.5, zorder=1)
    for (lab, col, noise, v), dx, mk in zip(groups, (-0.12, 0.0, 0.12), ('o', 's', '^')):
        b.errorbar(hours + dx, v, noise, fmt=mk + '-', ms=2.8, color=col, ecolor=col, elinewidth=0.5, lw=0.9, capsize=0, label=lab)
    b.set_xlim(0.8, 12.2); b.set_ylim(-1700, 4300); b.set_xticks([2, 4, 6, 8, 10, 12])
    b.set_xlabel('hours since the flare peak'); b.set_ylabel('flux excess (ppm)')
    b.set_title('(b) by flare size', loc='left', fontsize=8)
    b.legend(loc='upper right', handlelength=1.6, title='flares by energy', title_fontsize=7)
    save(fig, 'fig6_tic176980970')


def fig8():
    """The infrared signature: what a swarm would stop emitting, what the stars do after flares, and the infrared rise against
    the visible one. Numbers: paper/infrared_stack.json (flarestack/extra/infrared_flares.py) and paper/infrared_vs_visible.json
    (flarestack/extra/infrared_vs_visible.py); nothing is typed in here."""
    paper = os.path.dirname(HERE)
    stack = json.load(open(os.path.join(paper, 'infrared_stack.json')))
    vis = json.load(open(os.path.join(paper, 'infrared_vs_visible.json')))
    F, TS = 0.001258, 3257.0                                           # the example of the paper: TIC 176980970

    def planck_ratio(lam, t1, t2):
        return np.expm1(14387.77 / (lam * t2)) / np.expm1(14387.77 / (lam * t1))

    def emission(lam, tc):                                             # share of the star's light at lam that a swarm in all directions emits, percent
        return 100 * F * planck_ratio(lam, tc, TS) * (TS / tc) ** 4

    fig, (a, b, c) = plt.subplots(1, 3, figsize=(COL2, 2.45), gridspec_kw=dict(width_ratios=[1.0, 1.12, 1.0], wspace=0.36))
    # (a) the prediction against wavelength
    lam = np.geomspace(1.5, 30, 200)
    for x0, lab in ((3.4, 'W1'), (4.6, 'W2'), (12.0, 'W3'), (22.0, 'W4')):
        a.axvspan(x0 / 1.09, x0 * 1.09, color=BAND, lw=0, zorder=0); a.text(x0, 1.01, lab, transform=a.get_xaxis_transform(), ha='center', va='bottom', fontsize=6, color=INK2)
    for tc, col in ((1000.0, ORANGE), (600.0, VIOLET), (300.0, BLUE)):
        g = emission(lam, tc); belt = g * (4 / np.pi) / (TS / (tc * 2 ** 0.25)) ** 2
        a.plot(lam, g, color=col, lw=1.2, label='%d K' % tc); a.plot(lam, belt, color=col, lw=1.0, ls=(0, (3, 2)))
    a.axhline(100 * F, color=INK, lw=0.7, ls=':'); a.text(29, 100 * F * 0.8, 'uncovered star, $f$', fontsize=6.5, color=INK, va='top', ha='right')
    a.plot([], [], color=INK2, lw=1.2, label='all directions'); a.plot([], [], color=INK2, lw=1.0, ls=(0, (3, 2)), label='belt, in its plane')
    a.set_xscale('log'); a.set_yscale('log'); a.set_xlim(1.5, 30); a.set_ylim(0.004, 40)
    a.set_xticks([2, 5, 10, 20]); a.set_xticklabels(['2', '5', '10', '20']); a.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); a.set_yticks([0.01, 0.1, 1, 10]); a.set_yticklabels(['0.01', '0.1', '1', '10'])
    a.set_xlabel(r'wavelength ($\mu$m)'); a.set_ylabel("swarm's emission (% of the star's light)")
    a.set_title('(a) what a turned swarm stops emitting', loc='left', fontsize=8, pad=11)
    a.legend(loc='upper left', handlelength=1.6, ncol=1, borderaxespad=0.1, labelspacing=0.2, fontsize=6.5)
    # (b) the stars after their flares
    centre = {'12 to 1 h before': (-6.5, 5.5), '0 to 1 h after': (0.5, 0.5), '1 to 4 h after': (2.5, 1.5), '4 to 8 h after': (6.0, 2.0), '8 to 12 h after': (10.0, 2.0)}
    b.axhline(0, color=AXIS, lw=0.5, zorder=1); b.axvline(0, color=AXIS, lw=0.5, ls=':', zorder=1)
    lo46, hi46 = F * 100 - emission(4.6, 600.0), F * 100 - emission(4.6, 1000.0)
    lo34, hi34 = F * 100 - emission(3.4, 1000.0), F * 100 - emission(3.4, 600.0)
    b.fill_between([0, 7.5], [hi46, hi46], [lo46, lo46], color=ORANGE, alpha=0.22, lw=0, zorder=0)
    b.fill_between([0, 7.5], [lo34, lo34], [hi34, hi34], color=BLUE, alpha=0.18, lw=0, zorder=0)
    b.text(7.7, 0.5 * (lo46 + hi46), 'warm swarm,\nall directions', fontsize=6.5, color=INK2, va='center')
    for key, col, mk, dx, lab in (('TESS stars|3.4', BLUE, 'o', -0.18, r'3.4 $\mu$m'), ('TESS stars|4.6', ORANGE, 's', 0.18, r'4.6 $\mu$m')):
        rows = [r for r in stack[key] if r['window'] in centre]
        x = np.array([centre[r['window']][0] for r in rows]); w = np.array([centre[r['window']][1] for r in rows])
        y = np.array([r['diff'] for r in rows]); e = np.array([r['diff_err'] for r in rows])
        b.errorbar(x + dx, y, yerr=e, xerr=w, fmt=mk, ms=3.2, color=col, ecolor=col, elinewidth=0.6, capsize=0, label=lab, zorder=3)
    b.set_xlim(-12.5, 12.5); b.set_ylim(-1.25, 1.85); b.set_xticks([-12, -8, -4, 0, 4, 8, 12])
    b.set_xlabel('hours since the flare peak'); b.set_ylabel('change in infrared flux (%)')
    b.set_title('(b) after the flares of 250 stars', loc='left', fontsize=8, pad=11); b.legend(loc='upper left', handlelength=1.2, borderaxespad=0.2)
    # (c) the infrared rise against the visible rise at the same moment
    v = np.geomspace(0.05, 40, 50); q = vis['share_middle_star']
    for tf, ls in (('10000', '-'), ('6000', (0, (4, 2))), ('5300', ':')):
        c.plot(v, q[tf][0] * v, color=INK2, lw=0.9, ls=ls, label='%s K' % format(int(tf), ','))
    for band, col, mk, dx in (('3.4', BLUE, 'o', 0.94), ('4.6', ORANGE, 's', 1.06)):
        rows = vis[band]['bins']
        c.errorbar([r['visible'] * dx for r in rows], [r['seen'] for r in rows], yerr=[r['seen_err'] for r in rows], fmt=mk, ms=3.2, color=col, ecolor=col, elinewidth=0.6, capsize=0, zorder=3)
    c.set_xscale('log'); c.set_yscale('log'); c.set_xlim(0.06, 40); c.set_ylim(0.02, 8)
    c.set_xticks([0.1, 1, 10]); c.set_xticklabels(['0.1', '1', '10']); c.set_yticks([0.1, 1]); c.set_yticklabels(['0.1', '1'])
    c.set_xlabel('rise in visible light at that moment (%)'); c.set_ylabel('rise in infrared flux (%)')
    c.set_title('(c) infrared against visible', loc='left', fontsize=8, pad=11); c.legend(loc='upper left', handlelength=1.8, title='flare as a blackbody of', title_fontsize=6.5, borderaxespad=0.2)
    save(fig, 'fig7_infrared')
    print('  band of the warm swarm in all directions: %.2f to %.2f%% at 4.6 um, %.2f to %.2f%% at 3.4 um' % (lo46, hi46, hi34, lo34))


if __name__ == '__main__':
    todo = sys.argv[1:] or ['1', '2', '3', '4', '5', '7', '8']      # fig6 (the two stars simulated in depth, first version of the search) is no longer in the paper
    for k in todo:
        globals()['fig' + k]()
