#!/usr/bin/env python3
"""flarestack: test the "flare reflex" idea on public Kepler and TESS light curves.

Stage 1 (this file). For one star it downloads the light curves, finds the flares, removes the
star's own slow variability without touching the hours after each flare, and saves what the star
did in the hours around each of its biggest flares, lined up on the flare's peak. It also saves
the same thing for random moments with no flare, which is the star's real noise.

Stage 2 (afterglow.py) reads those saved curves, models the natural fade of each star's flares
and looks for a level step with a sharp end on top of it.

Everything runs locally. Data come from the public MAST archive over plain HTTPS.
There are no accounts, no cloud jobs and no AI calls in here.

  python flarestack.py star  --mission kepler --id 9726699 --plot
  python flarestack.py batch --mission tess --list targets_min20.txt --out out_tier1
  python flarestack.py report --out out_tier1
  python flarestack.py targets --min-flares 20 --out targets_min20.txt
  python flarestack.py clean
"""
import argparse, csv, http.client, json, os, re, shutil, sys, threading, time, urllib.parse, urllib.request, warnings
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
import numpy as np

VERSION = 2
S3 = 'https://stpubdata.s3.amazonaws.com/'
MAST = 'https://mast.stsci.edu/api/v0/invoke'
VIZIER = 'https://vizier.cfa.harvard.edu/viz-bin/asu-tsv'
UA = {'User-Agent': 'flarestack/0.2 (python-urllib)'}
QUALITY = {'tess': 175, 'kepler': 1130799}      # the archives' standard "bad data" bit masks
BW_H = 1 / 6                                     # stacking bin in hours: 10 minutes for fast data; set per star to the sampling itself for 30-minute data
# All times in hours. pre: data used before the flare. gap: quiet margin before the flare starts.
# wmax: end of the test window, counted from the flare's peak. post: end of the window; the hours
# between wmax and post, like the hours before the flare, fix the baseline and are never tested.
# stats: windows after the peak for the summary. hold/rec: fake step used to measure pipeline losses.
WINDOWS = {'short': dict(pre=4.0, gap=0.5, wmax=4.0, post=9.0, stats=[(0.5, 2), (2, 4), (0.5, 3)], hold=3.0, rec=(0.5, 2)),
           'long': dict(pre=8.0, gap=0.5, wmax=12.0, post=20.0, stats=[(1, 3), (3, 8), (8, 12), (1, 8)], hold=8.0, rec=(3, 8))}
CLASSES = [('top5', 0.05), ('top10', 0.10), ('top25', 0.25), ('top50', 0.50)]     # biggest flares first, by energy
# bin: how the points inside one 10-minute bin are combined (flares only ever add light, so the median is safer than the mean)
# order_*: order of the smooth baseline fitted around each flare, for stars detrended by rotation phase or not
OPTS = dict(bin='median', order_phase=1, order_smooth=2)
NULL_KEEP, NULL_UNIT = 150, 4e-6                 # no-flare curves saved per star, stored as whole numbers of 4 ppm
NMATCH = 6                                       # no-flare curves kept per flare at the same rotation phase
MATCH_ORDER = [m * s for m in range(1, 9) for s in (1, -1)]      # rotations away: 1, -1, 2, -2, ...
warnings.filterwarnings('ignore', category=RuntimeWarning)


# ---------------------------------------------------------------- data access
_local = threading.local()                       # per thread: the connections it keeps open, one per host
_POOL = None                                     # per process: the threads that fetch files, kept alive between stars


def _fetch_pool():
    global _POOL
    if _POOL is None:
        _POOL = ThreadPoolExecutor(8)
    return _POOL


def http_get(url, timeout=120, retries=4):
    """Fetch a URL over a connection that is kept open and used again for the next file from the same host.
    Opening a fresh secure connection costs several round trips, and a new connection starts slowly.
    Anything unusual (a redirect, an error page, a dropped connection) falls back to a plain one-off request."""
    u = urllib.parse.urlsplit(url)
    conns = _local.__dict__.setdefault('conns', {})
    for k in range(retries):
        try:
            if u.scheme == 'https':
                c = conns.get(u.netloc)
                if c is None:
                    c = conns[u.netloc] = http.client.HTTPSConnection(u.netloc, timeout=timeout)
                try:
                    c.request('GET', u.path + ('?' + u.query if u.query else ''), headers=UA)
                    r = c.getresponse()
                    data = r.read()
                    if r.status == 200:
                        return data
                except Exception:
                    pass
                c.close(); conns.pop(u.netloc, None)          # start afresh next time
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read()
        except Exception:
            if k == retries - 1:
                raise
            time.sleep(1.5 * 2 ** k)


def _tess_rows(rows):
    """Catalogue rows -> {star: [(sector, file address), ...]}, keeping only single-sector 2-minute light curves."""
    out = {}
    for r in rows:
        oid = r['obs_id']
        if abs(r['t_exptime'] - 120) > 1 or len(re.findall(r'-s\d{4}-', oid)) != 1 or not oid.endswith('-s'):
            continue                     # skip 20-second files and multi-sector summaries
        t16, sec = oid.split('-')[2], int(r['sequence_number'])
        out.setdefault(str(int(t16)), set()).add((sec, '%stess/public/tid/s%04d/%s/%s/%s/%s/%s_lc.fits' % (S3, sec, t16[0:4], t16[4:8], t16[8:12], t16[12:16], oid)))
    return {k: sorted(v) for k, v in out.items()}


def tess_urls_many(tics, chunk=40):
    """The catalogue question for many stars at once: 1 s for 50 stars instead of 0.7 s for each."""
    out = {str(int(t)): [] for t in tics}
    tics = list(out)
    for i in range(0, len(tics), chunk):
        page, pages = 1, 1
        while page <= pages:
            req = {'service': 'Mast.Caom.Filtered', 'format': 'json', 'pagesize': 5000, 'page': page, 'params': {'columns': 'obs_id,sequence_number,t_exptime', 'filters': [
                {'paramName': 'obs_collection', 'values': ['TESS']}, {'paramName': 'target_name', 'values': tics[i:i + chunk]},
                {'paramName': 'dataproduct_type', 'values': ['timeseries']}, {'paramName': 'provenance_name', 'values': ['SPOC']}]}}
            ans = json.loads(http_get(MAST + '?' + urllib.parse.urlencode({'request': json.dumps(req)})))
            pages = int(ans.get('paging', {}).get('pagesFiltered', 1) or 1)
            for k, v in _tess_rows(ans.get('data', [])).items():
                out[k] = sorted(set(out.get(k, [])) | set(v))
            page += 1
    return out


def tess_urls(tic):
    """One catalogue question lists the sectors with 2-minute data; file names follow from the answer."""
    return tess_urls_many([tic])[str(int(tic))]


HLSP = 'https://archive.stsci.edu/hlsps/'
FFI_MAX_S = 300                                  # full-frame light curves are used only where sampled every 200 seconds (sectors 56 on)


def tess_ffi_urls_many(tics, chunk=40):
    """Full-frame light curves (the TESS-SPOC files at MAST) for many stars at once: {star: [(sector, address), ...]}.
    They have the layout of the 2-minute files. Only sectors sampled every 200 seconds are listed: at 10 and 30
    minutes a flare is a few points long and the finder is not reliable."""
    out = {str(int(t)): [] for t in tics}
    tics = list(out)
    for i in range(0, len(tics), chunk):
        page, pages = 1, 1
        while page <= pages:
            req = {'service': 'Mast.Caom.Filtered', 'format': 'json', 'pagesize': 5000, 'page': page, 'params': {'columns': 'target_name,sequence_number,t_exptime,dataURL', 'filters': [
                {'paramName': 'obs_collection', 'values': ['HLSP']}, {'paramName': 'target_name', 'values': tics[i:i + chunk]},
                {'paramName': 'dataproduct_type', 'values': ['timeseries']}, {'paramName': 'provenance_name', 'values': ['TESS-SPOC']}]}}
            ans = json.loads(http_get(MAST + '?' + urllib.parse.urlencode({'request': json.dumps(req)})))
            pages = int(ans.get('paging', {}).get('pagesFiltered', 1) or 1)
            for r in ans.get('data', []):
                k = str(r.get('target_name'))
                # single-sector light curves only: the archive also lists multi-sector summaries ("_dvt.fits") under the last sector's number
                if (k in out and r.get('dataURL') and r.get('sequence_number') is not None and 0 < (r.get('t_exptime') or 0) <= FFI_MAX_S
                        and r['dataURL'].endswith('_lc.fits') and len(re.findall(r'-s\d{4}', r['dataURL'].rsplit('/', 1)[1])) == 1):
                    out[k].append((int(r['sequence_number']), HLSP + r['dataURL'].split('HLSP/', 1)[1]))      # the archive's plain file address
            page += 1
    return {k: sorted(set(v)) for k, v in out.items()}


def kepler_urls(kic, cadence):
    k9 = '%09d' % int(kic)
    xml = http_get('%s?list-type=2&prefix=kepler/public/lightcurves/%s/%s/' % (S3, k9[:4], k9))
    ns = {'s': 'http://s3.amazonaws.com/doc/2006-03-01/'}
    keys = [e.text for e in ET.fromstring(xml).findall('.//s:Key', ns)]
    suf = '_slc.fits' if cadence == 'short' else '_llc.fits'
    return [(i, S3 + k) for i, k in enumerate(sorted(k for k in keys if k.endswith(suf)))]


KEPLER_FLARES = 'kepler_flares.tsv'              # local copy of the published flare list (Yang and Liu 2019, table 2)
_KF = None


def kepler_flares(kic):
    """The published flares of one Kepler star: rows of (begin, end) in Kepler days.
    In Kepler's 30-minute data our own flare finder mistakes the brightness swing of fast-spinning stars for
    flares, so the vetted published list is used instead. It is fetched once (7 MB) and kept next to the script."""
    global _KF
    if _KF is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), KEPLER_FLARES)
        if not os.path.exists(path):
            txt = http_get(VIZIER + '?-source=J/ApJS/241/29/table2&-out=KIC&-out=Begin&-out=End&-out=logE&-out.max=unlimited', timeout=900).decode()
            rows = [l for l in txt.splitlines() if l and l.lstrip()[:1].isdigit() and '\t' in l]
            with open(path + '.part', 'w') as fh:
                fh.write('\n'.join(rows) + '\n')
            os.replace(path + '.part', path)
        a = np.loadtxt(path, delimiter='\t')
        a = a[np.argsort(a[:, 0], kind='stable')]
        _KF = (a[:, 0].astype(np.int64), a[:, 1:3])
    k, be = _KF
    i0, i1 = np.searchsorted(k, [int(kic), int(kic) + 1])
    return be[i0:i1]


def fetch(url, cache):
    path = os.path.join(cache, url.rsplit('/', 1)[1])
    if not os.path.exists(path):
        data = http_get(url)
        with open(path + '.part', 'wb') as fh:
            fh.write(data)
        os.replace(path + '.part', path)
    return path


def read_lc(path, mission):
    from astropy.io import fits
    with fits.open(path, memmap=False) as h:
        d = h[1].data
        t, f = np.asarray(d['TIME'], float), np.asarray(d['PDCSAP_FLUX'], float)
        q = np.asarray(d['QUALITY' if mission == 'tess' else 'SAP_QUALITY'])
    ok = np.isfinite(t) & np.isfinite(f) & ((q & QUALITY[mission]) == 0)
    t, f = t[ok], f[ok]
    return t, f / np.median(f)


# ---------------------------------------------------------------- small helpers
def mad_std(x):
    x = x[np.isfinite(x)]
    return 1.4826 * np.median(np.abs(x - np.median(x))) if x.size else np.nan


def chunks(t, gap=0.5, minlen=1.0, rate=None):
    """Unbroken stretches of data. rate: each point's own sampling interval; a stretch also ends where it changes."""
    cut = np.diff(t) > gap
    if rate is not None:
        cut |= np.abs(np.diff(rate)) > 0.2 * np.minimum(rate[1:], rate[:-1])
    e = np.concatenate([[0], np.where(cut)[0] + 1, [len(t)]])
    return [(a, b) for a, b in zip(e[:-1], e[1:]) if b - a > 50 and t[b - 1] - t[a] > minlen]


def bin_mean(t, y, t0, bw, nb, need, how='mean'):
    k = np.floor((t - t0) / bw).astype(int)
    ok = np.isfinite(y) & (k >= 0) & (k < nb)
    k, y = k[ok], y[ok]
    c = np.bincount(k, minlength=nb)
    if how == 'mean':
        return np.where(c >= need, np.bincount(k, weights=y, minlength=nb) / np.maximum(c, 1), np.nan)
    o = np.argsort(k, kind='stable')                       # median per bin: lay each bin's points out as one row
    k, y = k[o], y[o]
    first = np.concatenate([[0], np.cumsum(c)[:-1]])
    M = np.full((nb, max(1, int(c.max()) if len(c) else 1)), np.nan)
    M[k, np.arange(len(k)) - first[k]] = y
    return np.where(c >= need, np.nanmedian(M, axis=1), np.nan)


# ---------------------------------------------------------------- flares
def detect_flares(t, f, dt, wdet_h=3.0, nsig=3.0, nmin=3, cap_h=8.0):
    """Flares = runs of at least nmin points more than nsig sigma above a running median."""
    from scipy.ndimage import median_filter, binary_dilation
    n = max(5, int(round(wdet_h / 24 / dt)) | 1)
    base, hot = median_filter(f, size=n, mode='nearest'), np.zeros(len(f), bool)
    for _ in range(2):                    # re-estimate the baseline with flare points bridged over
        d = f - base
        hot = binary_dilation(d > 2.5 * mad_std(d[~hot]), iterations=2)
        if (~hot).sum() < 10:
            break
        g = f.copy()
        g[hot] = np.interp(t[hot], t[~hot], f[~hot])
        base = median_filter(g, size=n, mode='nearest')
    d = f - base
    s = mad_std(d[~hot])
    edge = np.flatnonzero(np.diff(np.concatenate([[0], (d > nsig * s).astype(np.int8), [0]])))
    cap, out, last = int(cap_h / 24 / dt), [], -1
    for a, b in zip(edge[::2], edge[1::2]):
        if b - a < nmin or a <= last:
            continue
        i0 = a
        while i0 > 0 and d[i0 - 1] > s:
            i0 -= 1
        i1, quiet, j = b - 1, 0, b
        while j < len(d) and j - b < cap and quiet < 3:
            if d[j] < s:
                quiet += 1
            else:
                quiet, i1 = 0, j
            j += 1
        seg = d[i0:i1 + 1]
        out.append((i0, i0 + int(np.argmax(seg)), i1, float(seg.max()), float(seg.sum() * dt * 86400)))
        last = i1
    return out, s


# ---------------------------------------------------------------- rotation
def lomb_period(t, f, pmin=0.1, pmax=10.0):
    from astropy.timeseries import LombScargle
    nb = int((t[-1] - t[0]) / (20 / 1440)) + 1
    fb = bin_mean(t, f, t[0], 20 / 1440, nb, 1)
    tb = t[0] + (np.arange(nb) + 0.5) * 20 / 1440
    ok = np.isfinite(fb)
    span = t[-1] - t[0]
    pmax = min(pmax, span / 2)
    if ok.sum() < 50 or pmax <= pmin:
        return np.nan, 0.0
    freq = np.linspace(1 / pmax, 1 / pmin, int(5 * span * (1 / pmin - 1 / pmax)) + 10)
    pw = LombScargle(tb[ok], fb[ok] - fb[ok].mean()).power(freq)
    return float(1 / freq[np.argmax(pw)]), float(pw.max())


def pairs_for(P):
    """How many rotations each way to compare with: more for fast rotators, within about 1.2 days."""
    return int(np.clip(np.floor(1.2 / P), 2, 6))


def phase_resid(t, f, gp, P, dt, K, tol=15 / 1440):
    """Flux minus the same star 1..K rotations earlier and later, averaged.
    Removes spot modulation with no local smoothing, so a step lasting hours survives.
    gp marks the points allowed as comparison: no flares, and not the half day after a big flare,
    so that neither an afterglow nor a step can leak into the comparison (no "echo")."""
    tg, fg = t[gp], f[gp]
    if len(tg) < 10:
        return np.full(len(t), np.nan)
    def at(tq):
        j = np.clip(np.searchsorted(tg, tq), 1, len(tg) - 1)
        near = np.minimum(np.abs(tq - tg[j - 1]), np.abs(tg[j] - tq))
        v = np.interp(tq, tg, fg, left=np.nan, right=np.nan)
        v[near > max(tol, 1.5 * dt)] = np.nan
        return v
    pred = np.nanmean(np.vstack([0.5 * (at(t - k * P) + at(t + k * P)) for k in range(1, K + 1)]), axis=0)
    return f - pred


def best_phase_resid(t, f, gp, P0, dt):
    """Try the period, its double and small shifts; keep whichever leaves the flattest residual."""
    best, nb = (np.inf, None), int((t[-1] - t[0]) * 48) + 1
    for mult in (1.0, 2.0):
        if mult * P0 > (t[-1] - t[0]) / 5:
            continue
        for d in np.linspace(-0.02, 0.02, 9):
            r = phase_resid(t, f, gp, mult * P0 * (1 + d), dt, 1)
            sc = mad_std(bin_mean(t[gp], r[gp], t[0], 1 / 48, nb, 1))
            if np.isfinite(sc) and sc < best[0]:
                best = (sc, mult * P0 * (1 + d))
    if best[1] is None:
        return None, None
    return best[1], phase_resid(t, f, gp, best[1], dt, pairs_for(best[1]))


# ---------------------------------------------------------------- stacking
def lags(W):
    """Bin times in hours, counted from the flare's peak."""
    return np.arange(-int(round(W['pre'] / BW_H)), int(round(W['post'] / BW_H)) + 1) * BW_H


def stack(Y, pk, sb, eb, W, order):
    """One row per event, one column per 10-minute bin from W['pre'] hours before the peak to W['post']
    hours after it. For every event a smooth baseline is fitted to the control hours (before the flare,
    and after the test window) and subtracted. The flare itself is blanked."""
    k = np.rint(lags(W) / BW_H).astype(int)
    idx = pk[:, None] + k[None, :]
    y = np.where((idx >= 0) & (idx < len(Y)), Y[np.clip(idx, 0, len(Y) - 1)], np.nan)
    y[(idx >= sb[:, None] - 1) & (idx <= eb[:, None])] = np.nan
    pre_c = idx <= sb[:, None] - 1 - int(round(W['gap'] / BW_H))
    late = k * BW_H > W['wmax']
    post_c = np.broadcast_to(late, idx.shape)
    w = (np.isfinite(y) & (pre_c | post_c)).astype(float)
    ok = ((w * pre_c).sum(1) >= 0.5 * W['pre'] / BW_H) & ((w * post_c).sum(1) >= 0.6 * late.sum())      # also right when no event was passed in
    if not ok.any():
        return np.empty((0, len(k))), ok
    y, w = y[ok], w[ok]
    X = np.stack([(k * BW_H / W['post']) ** p for p in range(order + 1)], axis=1)
    A = np.einsum('bp,eb,bq->epq', X, w, X) + 1e-9 * np.eye(order + 1)
    beta = np.linalg.solve(A, np.einsum('bp,eb,eb->ep', X, w, np.nan_to_num(y))[..., None])[..., 0]
    return y - beta @ X.T, ok


def window_means(R, a, b, W):
    sel = (lags(W) > a) & (lags(W) <= b)
    m = np.nanmean(R[:, sel], axis=1)
    m[np.isfinite(R[:, sel]).mean(axis=1) < 0.4] = np.nan
    return m


# ---------------------------------------------------------------- one star
def prepare(t, f, mission, pmax_phase=2.5, known=None, rate=None):
    """Find flares (or take them from a published list) and the rotation period; return everything the stacking needs.
    rate: each point's own sampling interval, given when a star has stretches sampled differently (2 minutes and 200 seconds)."""
    dt = float(np.median(np.diff(t)))
    cks = chunks(t, rate=rate)
    # Each stretch is handled at its own sampling. A stretch sampled like the star as a whole uses the star's value,
    # so that nothing changes for stars with one sampling throughout.
    dtc = {}
    for a, b in cks:
        d = float(np.median(np.diff(t[a:b])))
        dtc[a] = dt if abs(d / dt - 1) < 0.05 else d
    flares, good, ndips = [], np.ones(len(t), bool), 0
    for a, b in cks if known is None else []:
        guard = int(round(10 / 1440 / dtc[a]))
        fl, s = detect_flares(t[a:b], f[a:b], dtc[a])
        # The same finder on the curve turned upside down. A real flare star gives almost no dips; a star with a
        # fast regular swing, or an eclipsing pair, gives many, and then its "flares" cannot be trusted either.
        ndips += len(detect_flares(t[a:b], 2.0 - f[a:b], dtc[a])[0])
        for i0, ipk, i1, amp, ed in fl:
            flares.append((t[a + i0], t[a + ipk], t[a + i1], amp, ed, s))
            good[max(a, a + i0 - 1):min(b, a + i1 + 1 + guard)] = False
    if known is not None:                 # published flares: begin and end are given; height and energy are measured here
        s = mad_std(np.diff(f)) / np.sqrt(2)
        for b0, e0 in known:
            i0, i1 = int(np.searchsorted(t, b0 - 0.5 * dt)), int(np.searchsorted(t, e0 + 0.5 * dt)) - 1
            if i1 < i0 or i0 < 2 or i1 > len(t) - 3 or t[i1 + 2] - t[i0 - 2] > (i1 - i0 + 4.5) * dt:
                continue                  # at the edge of the data or across a gap
            tb, ta = t[i0 - 2:i0].mean(), t[i1 + 1:i1 + 3].mean()
            fb, fa = f[i0 - 2:i0].mean(), f[i1 + 1:i1 + 3].mean()
            d = f[i0:i1 + 1] - (fb + (fa - fb) * (t[i0:i1 + 1] - tb) / (ta - tb))      # above a straight line from just before to just after
            if d.max() <= 0:
                continue
            flares.append((t[i0], t[i0 + int(np.argmax(d))], t[i1], float(d.max()), float(max(d.sum(), d.max()) * dt * 86400), s))
            good[i0 - 1:i1 + 2] = False
        # Short flares that the list leaves out show up as one or two high points. Mask every point that stands
        # 3.5 sigma away from the median of its four neighbours (either way, to stay unbiased), and the point after it.
        if len(f) > 8:
            d = f[2:-2] - np.median(np.stack([f[:-4], f[1:-3], f[3:-1], f[4:]]), axis=0)
            odd = np.zeros(len(f), bool)
            odd[2:-2] = (np.abs(d) > 3.5 * mad_std(d)) & (t[4:] - t[:-4] < 5 * dt)
            good &= ~odd
            good[1:] &= ~odd[:-1]
    fl = np.array(flares).reshape(-1, 6)
    per = [lomb_period(t[a:b][good[a:b]], f[a:b][good[a:b]]) for a, b in cks if good[a:b].sum() > 200]
    strong = [(pw, p) for p, pw in per if pw > 0.1 and np.isfinite(p)]
    # take the period from the chunk where it is clearest (a median would average a period with its half)
    P = float(max(strong)[1]) if len(strong) >= max(1, len(per) // 2) else np.nan
    mode = 'phase' if np.isfinite(P) and P <= pmax_phase else 'smooth'
    gp = good.copy()
    if mode == 'phase' and len(fl):       # keep the half day after each big flare out of the comparison data
        hours = 24 * sum(t[b - 1] - t[a] for a, b in cks)
        for i in np.argsort(-fl[:, 4])[:min(int(0.25 * len(fl)), int(0.25 * hours / 13))]:
            gp[(t >= fl[i, 0]) & (t <= fl[i, 1] + 0.5)] = False
    return dict(t=t, f=f, dt=dt, dtc=dtc, cks=cks, good=good, gp=gp, fl=fl, P=P, mode=mode, listed=known is not None, n_dips=ndips if known is None else None)


def binned(S, f):
    """Detrend (phase mode only) and put the flare-free data on one 10-minute grid, chunks separated by NaNs."""
    t, dt, good, gp, bw = S['t'], S['dt'], S['good'], S['gp'], BW_H / 24
    pad, Y, grid, off = int(40 / BW_H), [], [], 0
    first = 'Pck' not in S                 # first call: choose a period per chunk and remember it
    Pck = {} if first else S['Pck']
    for a, b in S['cks']:
        y, dta = f[a:b], S.get('dtc', {}).get(a, dt)           # this stretch's own sampling
        need = max(1, int(0.4 * bw / dta))
        if S['mode'] == 'phase':
            if first:
                Pck[a], y = best_phase_resid(t[a:b], f[a:b], gp[a:b], S['P'], dta)
            else:
                y = phase_resid(t[a:b], f[a:b], gp[a:b], Pck[a], dta, pairs_for(Pck[a])) if Pck[a] else None
        nb = int((t[b - 1] - t[a]) / bw) + 1
        Y.append(bin_mean(t[a:b][good[a:b]], y[good[a:b]], t[a], bw, nb, need, OPTS['bin']) if y is not None else np.full(nb, np.nan))
        Y.append(np.full(pad, np.nan))
        grid.append((t[a], off, nb))
        off += nb + pad
    S['Pck'] = Pck
    return np.concatenate(Y), grid


def to_bins(grid, times):
    out = np.full(len(times), -1)
    for t0, off, nb in grid:
        k = np.floor((times - t0) / (BW_H / 24)).astype(int)
        hit = (k >= 0) & (k < nb)
        out[hit] = off + k[hit]
    return out


def analyse(S, Y, grid, rng, npool=4000):
    """For each flare-size class and window set: the curves around the big isolated flares, the same
    for random moments (the null pool), and summary numbers for a few windows after the peak."""
    fl, order = S['fl'], OPTS['order_' + S['mode']]
    pk, sb, eb = to_bins(grid, fl[:, 1]), to_bins(grid, fl[:, 0]), to_bins(grid, fl[:, 2] + 10 / 1440)
    rank, res = np.argsort(-fl[:, 4]), []
    for cname, frac in CLASSES + ([('all', 1.0)] if S.get('listed') else []):
        sel = np.sort(rank[:max(1, int(round(frac * len(fl))))])
        for wname, W in WINDOWS.items():
            ts, te = fl[sel, 0], fl[sel, 2]
            # no other big flare from 3 h before the baseline hours (its afterglow would tilt the baseline) to the end of the window
            lo, hi = (W['pre'] + 3) / 24, W['post'] / 24
            iso = np.array([not np.any((np.delete(ts, i) > ts[i] - lo) & (np.delete(ts, i) < te[i] + hi)) for i in range(len(sel))])
            use = sel[iso & (pk[sel] >= 0) & (sb[sel] >= 0) & (eb[sel] >= 0)]
            R, ok = stack(Y, pk[use], sb[use], eb[use], W, order)
            use = use[ok]
            if len(use) < 8:
                continue
            j, pp = rng.integers(0, len(use), npool), rng.integers(0, len(Y), npool)      # same recipe at random moments
            Rn, _ = stack(Y, pp, pp - (pk[use] - sb[use])[j], pp + (eb[use] - pk[use])[j], W, order)
            row = dict(cls=cname, win=wname, n_class=int(len(sel)), n_used=int(len(use)), n_pool=int(len(Rn)), stats=[])
            for a, b in W['stats']:
                m, mn = window_means(R, a, b, W), window_means(Rn, a, b, W)
                m_ok = np.isfinite(m)
                n, sd = int(m_ok.sum()), float(np.nanstd(mn))
                led, slope, slope_se = np.log10(fl[use, 4][m_ok]), np.nan, np.nan
                if n >= 8 and np.ptp(led) > 0:
                    co, cov = np.polyfit(led, m[m_ok], 1, cov=True)
                    slope, slope_se = float(co[0]), float(np.sqrt(cov[0, 0]))
                row['stats'].append(dict(a=a, b=b, n=n, step_ppm=1e6 * float(np.nanmean(m)), median_ppm=1e6 * float(np.nanmedian(m)),
                                         null_mean_ppm=1e6 * float(np.nanmean(mn)), null_sd_ppm=1e6 * sd / np.sqrt(max(n, 1)),
                                         z=float((np.nanmean(m) - np.nanmean(mn)) / (sd / np.sqrt(max(n, 1)))) if sd > 0 and n else np.nan,
                                         slope_ppm_per_dex=1e6 * slope, slope_se_ppm_per_dex=1e6 * slope_se))
            row['profile_ppm'] = [round(1e6 * v, 1) for v in np.nanmean(R, axis=0)]
            row['profile_null_sd_ppm'] = [round(1e6 * v / np.sqrt(len(use)), 1) for v in np.nanstd(Rn, axis=0)]
            # The fairest noise sample: the same star at the same rotation phase a few turns away, with no big flare.
            # Whatever the detrending gets wrong at that phase is in these curves too.
            Rm, nfill = np.full((len(use), NMATCH, R.shape[1]), np.nan), np.zeros(len(use), int)
            for m in MATCH_ORDER if np.isfinite(S['P']) else []:
                d = m * S['P']
                tsm, tem = fl[use, 0] + d, fl[use, 2] + d
                free = np.array([not np.any((ts > a - lo) & (ts < b + hi)) for a, b in zip(tsm, tem)])
                pm, sm, em = to_bins(grid, fl[use, 1] + d), to_bins(grid, tsm), to_bins(grid, tem + 10 / 1440)
                cand = free & (pm >= 0) & (sm >= 0) & (em >= 0) & (nfill < NMATCH)
                if cand.any():
                    r, okm = stack(Y, pm[cand], sm[cand], em[cand], W, order)
                    ii = np.flatnonzero(cand)[okm]
                    Rm[ii, nfill[ii]] = r
                    nfill[ii] += 1
            row['n_matched'] = int((nfill > 0).sum())
            row['_use'], row['_R'], row['_Rn'], row['_Rm'] = use, R, Rn[np.isfinite(Rn).mean(1) > 0.8][:NULL_KEEP], Rm
            res.append(row)
    return res


def pick_class(res, want=15):
    """The most selective flare class that still has enough clean events to average."""
    n = {}
    for r in res:
        if r['win'] == 'short':
            n[r['cls']] = r['n_used']
    for c, _ in CLASSES + [('all', 1.0)]:
        if n.get(c, 0) >= want:
            return c
    return max(n, key=n.get) if n else None


def inject(S, res, cls, tau=1e-3):
    """Add a fake step of size tau after each used flare, rerun the detrending and stacking, and report the
    share that survives. That share (rec) lets stage 2 quote step sizes as they would be at the star."""
    t, fl, order = S['t'], S['fl'], OPTS['order_' + S['mode']]
    for row in res:
        if row['cls'] != cls:
            continue
        W, use = WINDOWS[row['win']], row['_use']
        f2 = S['f'].copy()
        for tp in fl[use, 1]:
            f2[(t >= tp + 5 / 1440) & (t < tp + W['hold'] / 24)] += tau
        Y2, grid = binned(S, f2)
        R2, _ = stack(Y2, to_bins(grid, fl[use, 1]), to_bins(grid, fl[use, 0]), to_bins(grid, fl[use, 2] + 10 / 1440), W, order)
        row['recovery'] = {}
        for st in row['stats']:
            rec = (float(np.nanmean(window_means(R2, st['a'], st['b'], W))) - st['step_ppm'] / 1e6) / tau
            row['recovery']['%g-%g' % (st['a'], st['b'])] = round(rec, 3)
            if rec > 0.05:
                st['tau5_ppm'] = round(5 * st['null_sd_ppm'] / rec, 1)
        r0 = row['recovery'].get('%g-%g' % W['rec'])
        row['rec'] = float(np.clip(r0, 0.3, 1.0)) if r0 is not None and np.isfinite(r0) else 1.0


def pack(R):
    """Curves as whole numbers of NULL_UNIT, to keep the saved files small. -32768 marks a missing value."""
    q = np.clip(np.rint(np.nan_to_num(R) / NULL_UNIT), -32767, 32767)
    q[~np.isfinite(R)] = -32768
    return q.astype(np.int16)


def unpack(q):
    R = q.astype(float) * NULL_UNIT
    R[q == -32768] = np.nan
    return R


def set_bin(dt_days):
    """Width of the stacking bins in hours: 10 minutes for fast data, the sampling itself for 30-minute data."""
    global BW_H
    BW_H = 1 / 6 if dt_days < 5 / 1440 else 24 * dt_days
    return BW_H


def run_star(mission, ident, cadence='short', cache='data', out='out', keep=True, plot=False, seed=1, urls=None, ffi=None):
    """ffi: with True, the star's full-frame light curves of sectors that have no 2-minute data are added
    (or pass the list of (sector, address) pairs yourself)."""
    T, rng = {}, np.random.default_rng(seed)
    os.makedirs(cache, exist_ok=True); os.makedirs(out, exist_ok=True)
    t0 = time.time()
    if urls is None:
        urls = tess_urls(ident) if mission == 'tess' else kepler_urls(ident, cadence)
    if not urls:
        return dict(mission=mission, id=int(ident), error='no light curves found')
    if ffi is True:
        ffi = tess_ffi_urls_many([ident])[str(int(ident))] if mission == 'tess' else []
    have = {u[0] for u in urls}
    extra = [u for u in (ffi or []) if u[0] not in have]          # a sector with 2-minute data is never read twice
    paths = list(_fetch_pool().map(lambda u: fetch(u[1], cache), list(urls) + extra))
    nbytes = sum(os.path.getsize(p) for p in paths)
    T['download_s'] = time.time() - t0; t0 = time.time()
    parts = [read_lc(p, mission) for p in paths]
    t, f = np.concatenate([p[0] for p in parts]), np.concatenate([p[1] for p in parts])
    rate = np.concatenate([np.full(len(p[0]), float(np.median(np.diff(p[0]))) if len(p[0]) > 2 else np.nan) for p in parts]) if extra else None
    o = np.argsort(t); t, f = t[o], f[o]
    if rate is not None:
        rate = rate[o]
    if not keep:
        for p in paths:
            os.remove(p)
    T['read_s'] = time.time() - t0; t0 = time.time()
    listed = mission == 'kepler' and cadence == 'long'
    # with four unbroken years and far less noise, removing the rotation pays for stars that turn in up to 6 days
    S = prepare(t, f, mission, pmax_phase=6.0 if listed else 2.5, known=kepler_flares(ident) if listed else None, rate=rate)
    T['flares_s'] = time.time() - t0; t0 = time.time()
    bw = set_bin(S['dt'])
    summ = dict(version=VERSION, mission=mission, id=int(ident), files=len(paths), files_ffi=len(extra), mb=round(nbytes / 1e6, 1), points=int(len(t)), bw_h=bw,
                days=round(float(sum(t[b - 1] - t[a] for a, b in S['cks'])), 1), cadence_s=round(S['dt'] * 86400, 1),
                n_flares=int(len(S['fl'])), n_dips=S['n_dips'], rot_period_d=None if not np.isfinite(S['P']) else round(S['P'], 4), mode=S['mode'],
                flares_from='published list' if listed else 'found here')
    if len(S['fl']) >= (8 if listed else 20):
        Y, grid = binned(S, S['f'])
        T['detrend_s'] = time.time() - t0; t0 = time.time()
        res = analyse(S, Y, grid, rng)
        T['stack_s'] = time.time() - t0; t0 = time.time()
        summ['cls'] = pick_class(res)
        inject(S, res, summ['cls'])
        T['inject_s'] = time.time() - t0
        ev = {}                           # what stage 2 needs, so that it never has to download anything
        for r in res:
            if r['cls'] == summ['cls']:
                w, u = r['win'], r['_use']
                ev[w + '_resid'] = r['_R'].astype(np.float32)
                ev[w + '_null'], ev[w + '_match'] = pack(r['_Rn']), pack(r['_Rm'])
                for name, col in (('tstart', 0), ('tpeak', 1), ('tend', 2), ('amp', 3), ('ed_s', 4), ('sig', 5)):
                    ev['%s_%s' % (w, name)] = S['fl'][u, col]
            for k in ('_use', '_R', '_Rn', '_Rm'):
                r.pop(k)
        if ev:
            np.savez_compressed(os.path.join(out, '%s_%d.npz' % (mission, int(ident))), **ev)
        summ['results'] = res
        if plot:
            make_plot(summ, res, os.path.join(out, '%s_%d.png' % (mission, int(ident))))
    summ['timing_s'] = {k: round(v, 2) for k, v in T.items()}
    with open(os.path.join(out, '%s_%d.json' % (mission, int(ident))), 'w') as fh:
        json.dump(summ, fh)
    return summ


def make_plot(summ, res, path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows = [r for r in res if r['cls'] == summ.get('cls')]
    if not rows:
        return
    fig, axes = plt.subplots(len(rows), 1, figsize=(8, 2.6 * len(rows)), squeeze=False)
    for ax, r in zip(axes[:, 0], rows):
        W = WINDOWS[r['win']]
        x, y, s = lags(W), np.array(r['profile_ppm']), np.array(r['profile_null_sd_ppm'])
        ax.fill_between(x, -s, s, color='0.85', label='noise from random moments (1 sigma)')
        ax.plot(x, y, color='#2a78d6', lw=1.2, label='average around %d flares' % r['n_used'])
        ax.axvline(W['wmax'], color='0.5', ls=':', lw=1); ax.axvline(0, color='0.5', lw=0.6); ax.axhline(0, color='0.3', lw=0.8)
        ax.set_ylabel('ppm'); ax.set_title('%s %d  %s flares, %s window' % (summ['mission'], summ['id'], r['cls'], r['win']), fontsize=9, loc='left')
        ax.legend(fontsize=7, frameon=False)
    axes[-1, 0].set_xlabel('hours from the flare peak (dotted line: end of the test window)')
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)


def headline(summ):
    """One line per star for summary.csv. The search itself is done by afterglow.py; these numbers only
    describe the star: how much brighter it was after its big flares, and how small a step its noise allows."""
    row = {k: summ.get(k) for k in ('mission', 'id', 'files', 'files_ffi', 'mb', 'days', 'n_flares', 'n_dips', 'rot_period_d', 'mode', 'cls', 'error')}
    g = {(r['cls'], r['win']): r for r in summ.get('results', [])}
    for w, cols in (('short', (('excess_05_2h_ppm', 0), ('excess_2_4h_ppm', 1))), ('long', (('excess_3_8h_ppm', 1), ('excess_8_12h_ppm', 2)))):
        r = g.get((summ.get('cls'), w))
        if not r:
            continue
        row['n_' + w] = r['n_used']
        for name, i in cols:
            v = r['stats'][i]['step_ppm']
            row[name] = round(v) if np.isfinite(v) else None      # a window can be empty when every flare outlasts it
        row['tau5_%s_ppm' % ('3h' if w == 'short' else '8h')] = r['stats'][-1].get('tau5_ppm')
    row['seconds'] = round(sum(summ.get('timing_s', {}).values()), 1)
    return row


FIELDS = ['mission', 'id', 'files', 'files_ffi', 'mb', 'days', 'n_flares', 'n_dips', 'rot_period_d', 'mode', 'cls', 'n_short', 'n_long', 'excess_05_2h_ppm', 'excess_2_4h_ppm',
          'excess_3_8h_ppm', 'excess_8_12h_ppm', 'tau5_3h_ppm', 'tau5_8h_ppm', 'seconds', 'error']


def tidy_summary(path):
    """Bring summary.csv into the present column layout with one row per star (the latest).
    Needed when columns were added since the file was begun, or when stars were run again."""
    if not os.path.exists(path):
        return 0
    with open(path, newline='') as fh:
        raw = list(csv.reader(fh))
    if not raw:
        return 0
    head, last = raw[0], {}
    for r in raw[1:]:
        names = head if len(r) == len(head) else FIELDS if len(r) == len(FIELDS) else None
        if names:
            d = dict(zip(names, r)); last[(d.get('mission'), d.get('id'))] = d
    if head != FIELDS or len(last) != len(raw) - 1:
        with open(path + '.part', 'w', newline='') as fh:
            wr = csv.DictWriter(fh, FIELDS, extrasaction='ignore')
            wr.writeheader(); wr.writerows(last.values())
        os.replace(path + '.part', path)
    return len(last)


def sweep(cache):
    """Delete downloaded light curves and half-finished downloads from the cache folder."""
    n = b = 0
    for f in os.listdir(cache) if os.path.isdir(cache) else []:
        if f.endswith(('.fits', '.part')):
            b += os.path.getsize(os.path.join(cache, f)); os.remove(os.path.join(cache, f)); n += 1
    return n, b


def _job(a):
    try:
        return run_star(*a[:3], cache=a[3], out=a[4], keep=a[5], urls=a[6] if len(a) > 6 else None, ffi=a[7] if len(a) > 7 else None)
    except Exception as e:                # one bad star must not stop a long run
        return dict(mission=a[0], id=int(a[1]), error='%s: %s' % (type(e).__name__, e))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = ap.add_subparsers(dest='cmd', required=True)
    for name in ('star', 'batch'):
        p = sub.add_parser(name)
        p.add_argument('--mission', choices=['tess', 'kepler'], required=True)
        p.add_argument('--cadence', choices=['short', 'long'], default='short', help='Kepler only')
        p.add_argument('--cache', default='data'); p.add_argument('--out', default='out')
        p.add_argument('--ffi', action='store_true', help='TESS: add the full-frame light curves (200-second sampling) of sectors that have no 2-minute data')
    sub.choices['star'].add_argument('--id', required=True)
    sub.choices['star'].add_argument('--plot', action='store_true')
    sub.choices['batch'].add_argument('--list', required=True, help='text file, one star id per line')
    sub.choices['batch'].add_argument('--workers', type=int, default=8, help='stars handled side by side; a worker mostly waits for the archive, so 8 fill a 150 Mbit/s link')
    sub.choices['batch'].add_argument('--keep', action='store_true', help='keep the downloaded files (use with --cache on a big disk or a mounted NAS)')
    sub.choices['batch'].add_argument('--min-free-gb', type=float, default=2.0, help='stop when the disk holding the cache has less free space than this')
    p = sub.add_parser('clean', help='delete downloaded files and leftovers; results are kept')
    p.add_argument('--cache', default='data')
    p = sub.add_parser('report', help='short text summary of a finished or running batch')
    p.add_argument('--out', default='out')
    p = sub.add_parser('targets', help='build a target list from a public flare catalogue: Yang+ 2023 (TESS) or Yang and Liu 2019 (Kepler)')
    p.add_argument('--mission', choices=['tess', 'kepler'], default='tess')
    p.add_argument('--min-flares', type=int, default=20); p.add_argument('--max-flares', type=int, default=10 ** 9); p.add_argument('--out', default='targets.txt')
    a = ap.parse_args()
    if a.cmd == 'star':
        s = run_star(a.mission, a.id, a.cadence, a.cache, a.out, keep=True, plot=a.plot, ffi=True if a.ffi else None)
        print(json.dumps(headline(s), indent=1))
    elif a.cmd == 'batch':
        ids = [l.split()[0] for l in open(a.list) if l.strip() and not l.startswith('#')]
        done = {f[:-5] for f in os.listdir(a.out) if f.endswith('.json')} if os.path.isdir(a.out) else set()
        todo = [i for i in ids if '%s_%d' % (a.mission, int(i)) not in done]       # rerunning resumes where it stopped
        os.makedirs(a.out, exist_ok=True); os.makedirs(a.cache, exist_ok=True)
        if not a.keep:
            sweep(a.cache)                # leftovers of an interrupted run
        if a.mission == 'kepler' and a.cadence == 'long':
            kepler_flares(0)              # fetch the published flare list once, before the workers start
        csv_path, t0 = os.path.join(a.out, 'summary.csv'), time.time()
        tidy_summary(csv_path)            # same columns as this version writes, before anything is appended
        new = not os.path.exists(csv_path)
        # Stars are handled in blocks, each with fresh worker processes, so memory use cannot creep up over a long run.
        # (Python's own max_tasks_per_child was tried first; on Python 3.12 it hung after every worker had done its share.)
        block, n, stop = 25 * a.workers, 0, False
        with open(csv_path, 'a', newline='') as fh:
            wr = csv.DictWriter(fh, FIELDS, extrasaction='ignore')
            if new:
                wr.writeheader()
            for i0 in range(0, len(todo), block):
                part = todo[i0:i0 + block]
                try:                                   # one catalogue question for the whole block (TESS); Kepler files are listed star by star
                    known = tess_urls_many(part) if a.mission == 'tess' else {}
                except Exception:
                    known = {}
                try:
                    more = tess_ffi_urls_many(part) if a.mission == 'tess' and a.ffi else {}
                except Exception:
                    more = {}
                with ProcessPoolExecutor(a.workers) as ex:
                    futs = [ex.submit(_job, (a.mission, i, a.cadence, a.cache, a.out, a.keep, known.get(str(int(i))), more.get(str(int(i))))) for i in part]
                    for fu in as_completed(futs):
                        n += 1
                        wr.writerow(headline(fu.result())); fh.flush()
                        if n % 25 == 0 or n == len(todo):
                            el = time.time() - t0
                            print('%d/%d stars, %.0f s elapsed, about %.0f min left' % (n, len(todo), el, el / n * (len(todo) - n) / 60), flush=True)
                        if shutil.disk_usage(a.cache).free < a.min_free_gb * 1e9:
                            print('stopping: less than %.1f GB free on the disk that holds %s. Free some space and rerun the same command to continue.' % (a.min_free_gb, a.cache), flush=True)
                            for f in futs:
                                f.cancel()
                            stop = True
                            break
                if stop:
                    break
        if not a.keep:
            sweep(a.cache)
    elif a.cmd == 'clean':
        n, b = sweep(a.cache)
        print('deleted %d downloaded files, %.0f MB freed' % (n, b / 1e6))
    elif a.cmd == 'report':
        tidy_summary(os.path.join(a.out, 'summary.csv'))          # one row per star, the latest
        rows = list(csv.DictReader(open(os.path.join(a.out, 'summary.csv'))))
        num = lambda k, rs: np.array([float(r[k]) for r in rs if r.get(k) not in ('', 'None', None)])
        ok = [r for r in rows if r['n_short'] or r['n_long']]
        print('%d stars done: %d with curves saved, %d with too few flares, %d failed' % (len(rows), len(ok), sum(1 for r in rows if not (r['n_short'] or r['n_long']) and not r['error']), sum(1 for r in rows if r['error'])))
        print('downloaded %.1f GB in total, %.0f s of work per star on average' % (num('mb', rows).sum() / 1e3, num('seconds', rows).mean()))
        for k, name in (('excess_05_2h_ppm', '0.5-2 h'), ('excess_2_4h_ppm', '2-4 h'), ('excess_3_8h_ppm', '3-8 h'), ('excess_8_12h_ppm', '8-12 h')):
            v = num(k, ok)
            if len(v):
                print('extra brightness %-7s after the peak: median %+5.0f ppm, positive in %.0f%% of stars' % (name, np.median(v), 100 * (v > 0).mean()))
        for k, name in (('tau5_3h_ppm', '3-hour'), ('tau5_8h_ppm', '8-hour')):
            v = num(k, ok)
            if len(v):
                print('noise limit for a %s step: best %.0f, median %.0f ppm; %d stars at or below 1000 ppm (0.1%%)' % (name, v.min(), np.median(v), (v <= 1000).sum()))
        print('The search for steps is done by:  python afterglow.py %s' % a.out)
    elif a.mission == 'kepler':
        txt = http_get(VIZIER + '?-source=J/ApJS/241/29/table1&-out=KIC&-out=Nf&-out.max=unlimited', timeout=600).decode()
        rows = [l.split('\t') for l in txt.splitlines() if l and l.lstrip()[:1].isdigit() and '\t' in l]
        kic, nf = np.array([int(r[0]) for r in rows]), np.array([int(r[1]) for r in rows])
        pick = (nf >= a.min_flares) & (nf <= a.max_flares)
        order = np.argsort(-nf[pick])
        with open(a.out, 'w') as fh:
            fh.write('# KIC ids with %d to %d flares in Yang and Liu 2019 (Kepler, 30-minute data), most flares first; second column: flares\n' % (a.min_flares, min(a.max_flares, nf.max())))
            fh.writelines('%d %d\n' % (k, n) for k, n in zip(kic[pick][order], nf[pick][order]))
        print('%d flares on %d stars in the catalogue; %d stars written to %s' % (nf.sum(), len(kic), int(pick.sum()), a.out))
    else:
        txt = http_get(VIZIER + '?-source=J/A%2BA/669/A15/table1&-out=TIC&-out.max=unlimited', timeout=600).decode()
        tics = np.array([int(l) for l in txt.splitlines() if l.strip().isdigit()])
        u, c = np.unique(tics, return_counts=True)
        pick = (c >= a.min_flares) & (c <= a.max_flares)
        keep = u[pick][np.argsort(-c[pick])]
        with open(a.out, 'w') as fh:
            fh.write('# TIC ids with %d to %d flares in Yang+ 2023 (TESS sectors 1-30), most flares first\n' % (a.min_flares, min(a.max_flares, c.max())))
            fh.writelines('%d\n' % k for k in keep)
        print('%d flares on %d stars in the catalogue; %d stars written to %s' % (len(tics), len(u), len(keep), a.out))


if __name__ == '__main__':
    main()
