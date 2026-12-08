#!/usr/bin/env python3
"""pietras_chart_raw.py: why the two flare models end up on the same line for TIC 176980970 (test 16; for the owner,
8 December 2026, who asked how models that differ so much can give almost the same curve on our data).

Top: the two models as published, nothing fitted. Each of the star's 14 largest flares is drawn with its own height and
with its width from its energy (ED / (k A)), and the 14 are averaged. Bottom: what the search's fade model makes of each
shape. It scales the shape, stretches it, and adds a slow fade; the slow fade comes out the same with both shapes and
carries most of the model's light in the hours that are tested.

    cd flarestack && FLARESTACK_REPAIR=1 .venv/bin/python -I extra/pietras_chart_raw.py     # writes notes/idea-1-flare-reflex/test-16-chart-raw.png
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

BLUE, ORANGE, INK, INK2, GREY, GRID, AXIS = '#257de0', '#f47230', '#191919', '#666666', '#8a8a8a', '#e7e7e7', '#9a9a9a'
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['STIXGeneral', 'DejaVu Serif'], 'mathtext.fontset': 'stix', 'font.size': 11,
                     'axes.edgecolor': AXIS, 'axes.linewidth': 0.7, 'axes.labelcolor': INK, 'text.color': INK, 'xtick.color': INK2, 'ytick.color': INK2,
                     'axes.spines.top': False, 'axes.spines.right': False, 'legend.frameon': False, 'savefig.bbox': 'tight'})
if not ag.REPAIR:
    sys.exit('set FLARESTACK_REPAIR=1')
PIE = pp.Template('two profiles, B1 and B2', pp.PROFILES['two profiles, B1 and B2'])
dav = lambda x: 0.689 * np.exp(-1.6 * x) + 0.303 * np.exp(-0.2783 * x)
z, meta, rec = ag.load(glob.glob(os.path.join(HERE, 'out_v3', '*_176980970.npz'))[0])
W = 'long'


def fitted(template):
    """The fade-only fit of the search with this shape: the scaled and stretched shape, the slow fade, both averaged over the flares."""
    pp.TEMPLATE = template
    row, groups = ag.search(z, meta, rec, ag.star_rng(meta))
    st = groups[W][0]
    _, _, _, (q, l, h, b4, q3, l3, b3) = st.fit(st.b_obs, st.yy)
    shape = 1e6 * b3[0] * st.C1[q3]                                                   # flare by flare
    tail = 1e6 * (b3[1] * st.S[:, None] + b3[2]) * st.E[l3][None, :]
    return row, st, dict(scale=float(b3[0]), stretch=float(ag.QS[q3]), tau=float(ag.SETS[W]['tl'][l3]), shape=shape, tail=tail)


rd, st, fd = fitted(None)
rp, _, fp = fitted(PIE)
t, pos, tp = st.t, st.t > 0, np.maximum(st.t, 0)
amp, ed = z[W + '_amp'].astype(float), z[W + '_ed_s'].astype(float)
hD, hP = np.clip(ed / (1.8 * amp) / 3600, 0.01, 3.0), np.clip(ed / (PIE.k * amp) / 3600, 0.01, 3.0)
rawD = 1e6 * amp[:, None] * dav(tp[None, :] / hD[:, None]) * pos[None, :]                 # as published: no scaling, no stretch, no slow fade
rawP = 1e6 * amp[:, None] * PIE(tp[None, :] / hP[:, None]) * pos[None, :]
curves = dict(data=1e6 * st.y, rawD=rawD, rawP=rawP, shD=fd['shape'], shP=fp['shape'], tail=(fd['tail'] + fp['tail']) / 2, totD=fd['shape'] + fd['tail'], totP=fp['shape'] + fp['tail'])

# every curve is averaged over the same cells as the measured points: the flares that have data in that half hour
test, edges = st.Wt > 0, np.arange(0.5, 12.01, 0.5)
mid, nfl, B = [], [], {k: [] for k in curves}
for a, b in zip(edges[:-1], edges[1:]):
    m = test & ((t > a) & (t <= b))[None, :]
    if m.any():
        mid.append((a + b) / 2); nfl.append(int(m.any(1).sum()))
        for k, M in curves.items():
            B[k].append(M[m].mean())
mid, nfl, B = np.array(mid), np.array(nfl), {k: np.array(v) for k, v in B.items()}
dat, full = B['data'], nfl == st.n
mband = test & ((t > 3) & (t <= 7.5))[None, :]
lvl = {k: float(M[mband].mean()) for k, M in curves.items()}
nice = lambda v: ('%.0f' % (round(v, -2) if v >= 1000 else round(v, -1) if v >= 100 else round(v))).replace('1400', '1,400').replace('1300', '1,300').replace('1500', '1,500')

fig, (a, b) = plt.subplots(2, 1, figsize=(7.2, 9.8), gridspec_kw=dict(hspace=0.42))
for ax in (a, b):
    ax.axhline(0, color=AXIS, lw=0.7)
    ax.axvspan(3, 7.5, color='#ececec', zorder=0)
    ax.set_xlim(0, 12); ax.set_ylim(-800, 4600); ax.set_xticks(range(0, 13, 1))
    ax.grid(True, axis='y', color=GRID, lw=0.6); ax.set_axisbelow(True)
    ax.set_ylabel('extra light of the star (ppm)')
    ax.plot(mid, dat, color=INK, lw=0.9, zorder=4)
    ax.plot(mid[full], dat[full], color=INK, ls='none', marker='o', ms=4, zorder=5)
    ax.plot(mid[~full], dat[~full], color=INK, ls='none', marker='o', ms=4, mfc='white', zorder=5)
    ax.text(5.25, -620, 'the level excess', ha='center', fontsize=10, color=INK2)

a.plot(mid, B['rawD'], color=BLUE, lw=2)
a.plot(mid, B['rawP'], color=ORANGE, lw=2)
a.plot([], [], color=INK, lw=0.9, marker='o', ms=4, label='measured, mean of 14 flares: about %s ppm from 3 to 7.5 h' % nice(lvl['data']))
a.plot([], [], color=BLUE, lw=2, label='Davenport\'s flare as published: about %s ppm there' % nice(lvl['rawD']))
a.plot([], [], color=ORANGE, lw=2, label='Pietras\'s flare as published: about %s ppm there' % nice(lvl['rawP']))
a.set_title('1. As published, the two models differ, and both leave\nfar too little light after 3 hours', loc='left', fontsize=12)
a.legend(loc='upper right', fontsize=9.5)

b.plot(mid, B['totD'], color=BLUE, lw=3.4, alpha=0.8, label='ordinary fading in total, Davenport\'s shape')
b.plot(mid, B['totP'], color=ORANGE, lw=1.4, label='ordinary fading in total, Pietras\'s shape')
b.plot(mid, B['tail'], color=GREY, lw=1.6, ls='--', label='of which the slow fade that the search adds (the same with both)')
b.plot(mid, B['shD'], color=BLUE, lw=2.6, alpha=0.55, ls=':', label='of which Davenport\'s flare: height x %.2f, stretched x %.1f' % (fd['scale'], fd['stretch']))
b.plot(mid, B['shP'], color=ORANGE, lw=1.3, ls=':', label='of which Pietras\'s flare: height x %.2f, stretched x %.1f' % (fp['scale'], fp['stretch']))
b.set_title('2. In the search each flare shape is scaled and stretched to fit,\nand a slow fade is added: the totals fall on one line', loc='left', fontsize=12)
b.legend(loc='upper right', fontsize=9.2)
b.set_xlabel('hours after the flare peak. Every point and line: the mean over the flares that have data\nin that half hour (open points: not yet all 14)')
out = os.path.join(os.path.dirname(HERE), 'notes', 'idea-1-flare-reflex', 'test-16-chart-raw.png')
fig.savefig(out, dpi=170)
print('written', out)
print('scores %.2f and %.2f' % (rd['z_long'], rp['z_long']))
print('fit: Davenport scale %.3f stretch %.2f tail %.1f h | Pietras scale %.3f stretch %.2f tail %.1f h' % (fd['scale'], fd['stretch'], fd['tau'], fp['scale'], fp['stretch'], fp['tau']))
print('mean from 3 to 7.5 h (ppm):', {k: round(v, 1) for k, v in lvl.items()})
print('largest gap between the two slow fades: %.1f ppm; between the two totals: %.1f ppm, from 3 h on: %.1f ppm; between the two fitted flare parts from 1.5 h on: %.1f ppm' % (
    np.abs(fd['tail'] - fp['tail'])[test].max(), np.abs(B['totD'] - B['totP']).max(), np.abs(B['totD'] - B['totP'])[mid > 3].max(), np.abs(B['shD'] - B['shP'])[mid > 1.5].max()))
print(' hours  flares measured | as published: Dav    Pie | fitted: Dav flare  Pie flare  slow fade | totals Dav   Pie')
for j in range(len(mid)):
    print(' %4.1f-%-4.1f %4d %8.0f | %16.0f %7.1f | %14.0f %10.0f %10.0f | %9.0f %6.0f' % (mid[j] - 0.25, mid[j] + 0.25, nfl[j], dat[j], B['rawD'][j], B['rawP'][j], B['shD'][j], B['shP'][j], B['tail'][j], B['totD'][j], B['totP'][j]))
