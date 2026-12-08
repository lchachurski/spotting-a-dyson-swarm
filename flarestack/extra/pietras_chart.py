#!/usr/bin/env python3
"""pietras_chart.py: test 16 in two pictures, for the owner (7 December 2026). Top: the flare shapes of Davenport et al.
(2014) and Pietras et al. (2022, two profiles with B1 and B2), each normalised to its peak. Bottom: the light of
TIC 176980970 after its 14 largest flares and what the search's fade model makes of it with each shape.

    cd flarestack && FLARESTACK_REPAIR=1 .venv/bin/python -I extra/pietras_chart.py     # writes notes/idea-1-flare-reflex/test-16-chart.png
"""
import glob, os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, 'extra'))
import pietras_profiles as pp                       # puts its PStar in place of afterglow.Star
import afterglow as ag

BLUE, ORANGE, INK, INK2, GRID, AXIS = '#257de0', '#f47230', '#191919', '#666666', '#e7e7e7', '#9a9a9a'
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['STIXGeneral', 'DejaVu Serif'], 'mathtext.fontset': 'stix', 'font.size': 11,
                     'axes.edgecolor': AXIS, 'axes.linewidth': 0.7, 'axes.labelcolor': INK, 'text.color': INK, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False, 'savefig.bbox': 'tight'})
if not ag.REPAIR:
    sys.exit('set FLARESTACK_REPAIR=1')
PIE = pp.Template('two profiles, B1 and B2', pp.PROFILES['two profiles, B1 and B2'])
dav = lambda x: 0.689 * np.exp(-1.6 * x) + 0.303 * np.exp(-0.2783 * x)
z, meta, rec = ag.load(glob.glob(os.path.join(HERE, 'out_v3', '*_176980970.npz'))[0])
width_min = 60 * np.median(np.clip(z['long_ed_s'] / (1.8 * z['long_amp']) / 3600, 0.01, 3.0))


def curves(template):
    """Mean over flares, in half-hour bins, of the data, the fade-only fit and the fade-plus-step fit (ppm)."""
    pp.TEMPLATE = template
    row, groups = ag.search(z, meta, rec, ag.star_rng(meta))
    st = groups['long'][0]
    _, _, _, (q, l, h, b4, q3, l3, b3) = st.fit(st.b_obs, st.yy)
    fade = b3[0] * st.C1[q3] + (b3[1] * st.S[:, None] + b3[2]) * st.E[l3][None, :]
    both = b4[0] * st.C1[q] + (b4[1] * st.S[:, None] + b4[2]) * st.E[l][None, :] + b4[3] * st.ST[h][None, :]
    test, edges = st.Wt > 0, np.arange(0, 12.01, 0.5)
    mid, out = [], {'data': [], 'fade': [], 'both': []}
    for a, b in zip(edges[:-1], edges[1:]):
        m = test & ((st.t > a) & (st.t <= b))[None, :]
        if m.any():
            mid.append((a + b) / 2)
            for k, M in (('data', st.y), ('fade', fade), ('both', both)):
                out[k].append(1e6 * M[m].mean())
    return row, np.array(mid), {k: np.array(v) for k, v in out.items()}


rd, td, cd = curves(None)
rp, tp, cp = curves(PIE)
fig, (a, b) = plt.subplots(2, 1, figsize=(7.2, 9.6), gridspec_kw=dict(hspace=0.5))

x = np.linspace(0, 10, 1001)
a.plot(x, dav(x), color=BLUE, lw=2, label='Davenport et al. 2014 (what the paper uses)')
a.plot(x, PIE(x), color=ORANGE, lw=2, label='Pietras et al. 2022 (two profiles)')
a.set_yscale('log'); a.set_ylim(1e-4, 1.3); a.set_xlim(0, 10)
a.grid(True, which='major', color=GRID, lw=0.6); a.set_axisbelow(True)
for xx in (5, 10):
    vd, vp = float(dav(xx)), float(PIE(xx))
    a.plot([xx, xx], [vp, vd], color=INK2, lw=0.8, ls=':')
    a.annotate('%.0f times less' % (vd / vp), (xx, np.sqrt(vd * vp)), xytext=(6 if xx < 10 else -6, 0), textcoords='offset points', ha='left' if xx < 10 else 'right', va='center', fontsize=10, color=INK2)
a.set_xlabel('time after the flare peak, in flare widths (one width is about %.0f minutes\nfor the largest flares of TIC 176980970)' % width_min)
a.set_ylabel('light of the flare, share of its peak')
a.set_title('1. The two models of a flare: Pietras\'s fades much faster', loc='left', fontsize=12)
a.legend(loc='upper right', fontsize=10)

b.axhline(0, color=AXIS, lw=0.7)
b.axvspan(3, 7.5, color='#ececec', zorder=0)
b.text(5.25, -560, 'the level excess', ha='center', fontsize=10, color=INK2)
b.plot(td, cd['data'], color=INK, lw=0.9, marker='o', ms=4, label='measured (mean of 14 flares)')
b.plot(td, cd['fade'], color=BLUE, lw=3.2, alpha=0.85, label='ordinary fading, Davenport\'s shape')
b.plot(tp, cp['fade'], color=ORANGE, lw=1.4, label='ordinary fading, Pietras\'s shape')
b.plot(td, cd['both'], color=BLUE, lw=3.2, alpha=0.45, ls='--', label='fading plus a level step, Davenport')
b.plot(tp, cp['both'], color=ORANGE, lw=1.4, ls='--', label='fading plus a level step, Pietras')
b.set_xlim(0, 12); b.set_ylim(-700, 4400); b.set_xticks(range(0, 13, 1))
b.grid(True, axis='y', color=GRID, lw=0.6); b.set_axisbelow(True)
b.set_xlabel('hours after the flare peak')
b.set_ylabel('extra light of the star (ppm)')
b.set_title('2. TIC 176980970: both models give the same ordinary fading\n'
            'score %.2f with Davenport\'s shape, %.2f with Pietras\'s (threshold 9.2)' % (rd['z_long'], rp['z_long']), loc='left', fontsize=12)
b.legend(loc='upper right', fontsize=9.5)
out = os.path.join(os.path.dirname(HERE), 'notes', 'idea-1-flare-reflex', 'test-16-chart.png')
fig.savefig(out, dpi=170)
print('written', out, '| width %.1f min | scores %.2f and %.2f' % (width_min, rd['z_long'], rp['z_long']))
for k in ('data', 'fade', 'both'):
    print(k, 'Davenport', np.round(cd[k]).astype(int).tolist())
    print(k, 'Pietras  ', np.round(cp[k]).astype(int).tolist())
