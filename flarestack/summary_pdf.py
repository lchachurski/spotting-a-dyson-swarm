#!/usr/bin/env python3
"""Build the PDF summary of the flare-reflex tests: conclusion first, then the stars to watch, then the numbers.

    python summary_pdf.py                       # writes ../reports/swarmspotting-summary-<date>.pdf
    python summary_pdf.py --out /path/file.pdf

Numbers are read from the result tables (out_v2/ and, if present, out_kepler/). The wording that cannot be
computed (what speaks for and against each star, what is running) lives in summary_text.json next to this script.
"""
import argparse, csv, datetime, json, os
import numpy as np
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
INK, MUTED, RULE, ACCENT = colors.HexColor('#1b2430'), colors.HexColor('#5b6675'), colors.HexColor('#d5dae1'), colors.HexColor('#2a78d6')


def fonts():
    """A font with full European characters if the Mac has one, else the built-in Helvetica."""
    for reg, bold in (('/System/Library/Fonts/Supplemental/Arial.ttf', '/System/Library/Fonts/Supplemental/Arial Bold.ttf'),
                      ('/Library/Fonts/Arial.ttf', '/Library/Fonts/Arial Bold.ttf')):
        if os.path.exists(reg) and os.path.exists(bold):
            pdfmetrics.registerFont(TTFont('Body', reg)); pdfmetrics.registerFont(TTFont('Body-Bold', bold))
            pdfmetrics.registerFontFamily('Body', normal='Body', bold='Body-Bold', italic='Body', boldItalic='Body-Bold')
            return 'Body', 'Body-Bold'
    return 'Helvetica', 'Helvetica-Bold'


def num(v):
    return float(v) if v not in ('', None, 'None') else np.nan


def pct(ppm):
    return '%+.2f%%' % (ppm / 1e4)


def table_stats(out_dir, lists=None, skip=None):
    """Counts from one results folder. lists: {label: file with star ids} to split the stars by batch.
    skip: file with the ids of stars left out of the search (they do not count as testable)."""
    s = dict(dir=out_dir, exists=False)
    p1, p2 = os.path.join(HERE, out_dir, 'summary.csv'), os.path.join(HERE, out_dir, 'stage2.csv')
    if not os.path.exists(p1):
        return s
    rows = list(csv.DictReader(open(p1)))
    ok = [r for r in rows if r['n_short'] or r['n_long']]
    left = {l.split()[0] for l in open(os.path.join(HERE, skip)) if l.strip() and not l.startswith('#')} if skip and os.path.exists(os.path.join(HERE, skip)) else set()
    s['left_out'] = sum(1 for r in ok if r['id'] in left)
    s.update(exists=True, stars=len(rows), curves=len(ok), failed=sum(1 for r in rows if r['error']), flares=int(np.nansum([num(r['n_flares']) for r in rows])),
             gb=float(np.nansum([num(r['mb']) for r in rows]) / 1e3), testable=sum(1 for r in rows if r['n_short'] and num(r['n_short']) >= 12 and r['id'] not in left), batches=[])
    for k, name in (('excess_05_2h_ppm', 'm1'), ('excess_2_4h_ppm', 'm2'), ('excess_3_8h_ppm', 'm3'), ('excess_8_12h_ppm', 'm4')):
        v = np.array([num(r[k]) for r in ok]); v = v[np.isfinite(v)]
        s[name] = float(np.median(v)) if len(v) else np.nan
    for label, path in (lists or {}).items():
        if os.path.exists(os.path.join(HERE, path)):
            ids = {l.split()[0] for l in open(os.path.join(HERE, path)) if l.strip() and not l.startswith('#')}
            r = [x for x in rows if x['id'] in ids]
            s['batches'].append(dict(label=label, ids=ids, listed=len(ids), done=len(r), curves=sum(1 for x in r if x['n_short'] or x['n_long']),
                                     testable=sum(1 for x in r if x['n_short'] and num(x['n_short']) >= 12 and x['id'] not in left), gb=float(np.nansum([num(x['mb']) for x in r]) / 1e3)))
    s['searched'] = 0
    if os.path.exists(p2):
        t = list(csv.DictReader(open(p2)))
        zc = [num(r[k]) for r in t for k in ('zc_short', 'zc_long') if r[k]]
        thr = max(5.0, max(zc) + 0.5) if zc else np.nan
        hi = [r for r in t if max(num(r['z_short']) if r['z_short'] else -9, num(r['z_long']) if r['z_long'] else -9) >= thr]
        tally = {}
        for r in hi:
            vs = [r['verdict_' + w] for w in ('short', 'long') if r['z_' + w] and num(r['z_' + w]) >= thr]
            order = ['candidate', 'not repeatable', 'not the same every time', 'tied to rotation', 'not level', 'too few flares', 'below threshold']
            v = sorted(vs, key=order.index)[0]; tally[v] = tally.get(v, 0) + 1
        s.update(searched=len(t), thr=thr, chance=max(zc) if zc else np.nan, above=len(hi), tally=tally, summary_rows=len(rows),
                 flagged=[r for r in t if r['candidate']], rows2=t)
        s['searched_of_done'] = len(ok) - s['left_out']
        # "testable" as the search counts it: 12 usable flares in a window set, flagged stars aside (they are not used for fake steps)
        testable = lambda ids=None: max(sum(1 for r in t if (ids is None or r['id'] in ids) and r['n_' + w] and num(r['n_' + w]) >= 12 and r['verdict_' + w] != 'candidate') for w in ('short', 'long'))
        s['testable'] = testable()
        for b in s['batches']:
            b['testable'] = testable(b['ids'])
        for hold, w in ((3, 'short'), (6, 'long')):
            v = np.array([num(r['found_%gh_ppm' % hold]) if r['found_%gh_ppm' % hold] else np.inf for r in t if r['n_' + w] and num(r['n_' + w]) >= 12 and r['verdict_' + w] != 'candidate'])
            s['found%d' % hold] = dict(n=len(v), p05=int((v <= 500).sum()), p1=int((v <= 1000).sum()), p2=int((v <= 2000).sum()), p5=int((v <= 5000).sum())) if len(v) else None
    return s


def build(out_path):
    body, bold = fonts()
    text = json.load(open(os.path.join(HERE, 'summary_text.json')))
    S = lambda name, **kw: ParagraphStyle(name, fontName=kw.pop('font', body), textColor=kw.pop('color', INK), **kw)
    st = dict(title=S('t', font=bold, fontSize=20, leading=24, spaceAfter=2), sub=S('s', fontSize=9.5, leading=13, color=MUTED, spaceAfter=10),
              h1=S('h1', font=bold, fontSize=13.5, leading=17, spaceBefore=12, spaceAfter=5), h2=S('h2', font=bold, fontSize=11, leading=14, spaceBefore=8, spaceAfter=3),
              p=S('p', fontSize=10, leading=14.2, spaceAfter=5), lead=S('lead', fontSize=11.5, leading=16, spaceAfter=6),
              li=S('li', fontSize=10, leading=14.2, leftIndent=12, bulletIndent=2, spaceAfter=2), small=S('sm', fontSize=8.5, leading=11.5, color=MUTED, spaceAfter=3),
              cell=S('c', fontSize=8.8, leading=11.5), cellb=S('cb', font=bold, fontSize=8.8, leading=11.5))
    P = lambda t, k='p': Paragraph(t, st[k])
    bullets = lambda items: [Paragraph(t, st['li'], bulletText='•') for t in items]

    def grid(rows, widths, head=True):
        data = [[Paragraph(str(c), st['cellb'] if (head and i == 0) else st['cell']) for c in r] for i, r in enumerate(rows)]
        t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1 if head else 0)
        t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LINEBELOW', (0, 0), (-1, -1), 0.4, RULE), ('LINEABOVE', (0, 0), (-1, 0), 0.8, INK),
                               ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3), ('LEFTPADDING', (0, 0), (-1, -1), 2), ('RIGHTPADDING', (0, 0), (-1, -1), 5)]))
        return t

    tess = table_stats('out_v2', {'First catalogue, 20 or more listed flares': 'targets_min20.txt', 'First catalogue, 5 to 19': 'targets_5to19.txt', 'First catalogue, 1 to 4': 'targets_1to4.txt',
                                  'Second catalogue, 5 or more': 'targets_seli_5plus.txt', 'Second catalogue, 1 to 4': 'targets_seli_1to4.txt'}, skip='out_v2/left_out.txt')
    kep = table_stats('out_kepler', {'Kepler flare stars': 'targets_kepler.txt'}, skip='out_kepler/hot_stars.txt')
    now = datetime.datetime.now()
    story = [P('Swarmspotting: where the flare test stands', 'title'), P('Summary written %s. Private working notes; nothing here is evidence that anyone is building anything around any star.' % now.strftime('%d %B %Y, %H:%M'), 'sub')]

    # ---- 1. the answer first
    story += [P('The short version', 'h1')] + [P(t, 'lead') for t in text['bottom_line']]
    story += bullets(text['key_points'])

    # ---- 2. stars to watch
    story += [P('The stars to watch', 'h1'), P(text['candidates_intro'])]
    for c in text['candidates']:
        block = [P(c['name'], 'h2'), P(c['what'])]
        block += [P('<b>For a step:</b> ' + c['for']), P('<b>Against:</b> ' + c['against']), P('<b>Standing:</b> ' + c['standing'])]
        img = os.path.join(HERE, c.get('picture', ''))
        if c.get('picture') and os.path.exists(img):
            wd = c.get('width', 170)
            block += [Image(img, width=wd * mm, height=wd * mm * c.get('aspect', 0.335)), P(c.get('caption', ''), 'small')]
        story.append(KeepTogether(block))
    if text.get('candidates_common'):
        story += [P('What holds for all of them', 'h2')] + bullets(text['candidates_common'])

    # ---- 3. the rest in numbers
    story += [PageBreak(), P('The rest in numbers', 'h1')]
    for src, name in ((tess, 'TESS (2-minute data; stars from the flare catalogues of Yang and others 2023 and Seli and others 2025)'), (kep, 'Kepler (30-minute data, stars from the Yang and Liu 2019 flare catalogue)')):
        if not src['exists']:
            continue
        story += [P(name, 'h2')]
        rows = [['Batch', 'Stars in the list', 'Done', 'With usable curves', 'Enough big flares to test', 'Streamed']]
        for b in src['batches']:
            rows.append([b['label'], '{:,}'.format(b['listed']), '{:,}'.format(b['done']), '{:,}'.format(b['curves']), '{:,}'.format(b['testable']), '%.0f GB' % b['gb']])
        rows.append(['All', '', '{:,}'.format(src['stars']), '{:,}'.format(src['curves']), '{:,}'.format(src['testable']), '%.0f GB' % src['gb']])
        story += [grid(rows, [52, 24, 20, 28, 28, 20]), Spacer(1, 5)]
        story += [P('Flares found: {:,}. Typical extra brightness after a big flare: {} at half an hour to 2 hours after the peak, {} at 2 to 4 hours, {} at 3 to 8 hours, {} at 8 to 12 hours.'.format(
            src['flares'], pct(src['m1']), pct(src['m2']), pct(src['m3']), pct(src['m4'])))]
        if src.get('searched'):
            lag = '' if src['searched'] >= 0.98 * src['searched_of_done'] else ' The search table is older than the batch: it covers {:,} of the {:,} stars with curves; the search of the rest runs when the batch ends.'.format(src['searched'], src['searched_of_done'])
            t = src['tally']
            out = ' ({} stars with curves are left out of the search and of the last-but-one column above: stars hotter than 6,500 K and, for TESS, stars whose flares are false)'.format(src['left_out']) if src['left_out'] else ''
            story += [P('Search: {:,} stars searched{}. Chance alone reached a score of {:.1f}, so the threshold was {:.1f}. {} stars scored above it: {}.{}'.format(
                src['searched'], out, src['chance'], src['thr'], src['above'], ', '.join('%d %s' % (v, {'candidate': 'passed every check'}.get(k, k)) for k, v in sorted(t.items(), key=lambda kv: -kv[1])), lag))]
            for hold in (3, 6):
                f = src.get('found%d' % hold)
                if f:
                    story += [P('A fake step lasting {} hours would have been found again at 0.05% or smaller in {:,} stars, at 0.1% in {:,}, at 0.2% in {:,} and at 0.5% in {:,}, of {:,} stars with enough flares.'.format(
                        hold, f['p05'], f['p1'], f['p2'], f['p5'], f['n']))]
    if text.get('kepler_limits'):
        story += [P(text['kepler_limits'])]
    story += [P('What these numbers do not cover', 'h2')] + bullets(text['limits'])

    # ---- 4. sources and what is running
    story += [KeepTogether([P('Sources in work', 'h1'), grid([['Source', 'What it is', 'State']] + text['sources'], [34, 84, 54])])]
    story += [P('What changed in the tool', 'h1')] + bullets(text['changes'])
    story += [P('Where the detail is', 'h1'), P(text['where'])]
    SimpleDocTemplate(out_path, pagesize=A4, leftMargin=19 * mm, rightMargin=19 * mm, topMargin=17 * mm, bottomMargin=17 * mm, title='Swarmspotting: where the flare test stands', author='swarmspotting').build(story)
    return out_path


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--out', default=os.path.join(HERE, '..', 'reports', 'swarmspotting-summary-%s.pdf' % datetime.date.today().isoformat()))
    a = ap.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    print('written', build(os.path.abspath(a.out)))
