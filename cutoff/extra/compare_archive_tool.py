#!/usr/bin/env python3
"""compare_archive_tool.py: my aperture sums against the archive's own Spectrophotometry Tool, image by image.

    python extra/compare_archive_tool.py out_pilot boyajian

The archive's table (one row per star, every column an array) is expected at out_pilot/archive_tool/<name>.vot. It comes from
    https://irsa.ipac.caltech.edu/api/spherex/spectrophotometry/async     (parameters POINT=ra,dec and DETECTOR=D1, D2, ...)
"""
import csv, io, os, re, sys, warnings
import numpy as np
from astropy.io.votable import parse

warnings.simplefilter('ignore')


def read_tool(path):
    txt = open(path).read()
    widths = dict((m.group(1), int(m.group(2))) for m in re.finditer(r'<FIELD ID="(\w+)" arraysize="(\d+)x\*"', txt))
    txt = re.sub(r'arraysize="\d+x\*"', 'arraysize="*"', txt)          # lists of fixed-width strings, which astropy does not read
    t = parse(io.BytesIO(txt.encode()), verify='ignore').get_first_table().to_table()
    out = {}
    for c in t.colnames:
        v = t[c][0]
        if c in widths:
            v = str(v); out[c] = np.array([v[i:i + widths[c]].strip() for i in range(0, len(v), widths[c])])
        else:
            if isinstance(v, (str, bytes)):
                out[c] = v
            else:
                v = np.ma.atleast_1d(v)
                out[c] = np.ma.filled(v, np.nan) if v.dtype.kind == 'f' else np.ma.filled(v, 0)
    return out


def main():
    out, name = sys.argv[1], sys.argv[2]
    a = read_tool(os.path.join(out, 'archive_tool', name + '.vot'))
    n = len(a['lambda'])
    print('archive tool: %d measurements; columns: %s' % (n, ', '.join(k for k in a if np.ndim(a[k]) and len(a[k]) == n)))
    mine = list(csv.DictReader(open(os.path.join(out, name + '.csv'))))
    g = lambda k, typ=float: np.array([typ(float(r[k])) for r in mine])
    m_mjd, m_w, m_f3, m_f5, m_f7, m_det, m_bad = g('mjd'), g('wave_um'), g('f3_ujy'), g('f5_ujy'), g('f7_ujy'), g('det', int), g('bad_core', int)
    mj, w, f, e, et = [np.asarray(a[k], float) for k in ('mjd', 'lambda', 'flux', 'flux_err', 'flux_err_tractor')]
    fl = np.asarray(a['flags']).astype(np.int64)
    pairs = []
    for i in range(n):
        d = abs(m_mjd - mj[i]) + 10 * (abs(m_w - w[i]) > 0.03)
        j = int(np.argmin(d))
        if d[j] < 0.0004:                                  # 35 seconds: the same exposure
            pairs.append((i, j))
    i, j = np.array(pairs).T
    print('matched by time: %d of %d archive rows, of my %d rows' % (len(pairs), n, len(mine)))
    print('wavelength, archive minus mine: median %+.5f um, scatter %.5f um' % (np.median(w[i] - m_w[j]), np.std(w[i] - m_w[j])))
    good = (m_bad[j] == 0) & np.isfinite(f[i]) & (f[i] > 0)
    for label, mf in (('3 x 3', m_f3), ('5 x 5', m_f5), ('7 x 7', m_f7)):
        r = mf[j] / f[i]
        txt = []
        for d in (1, 2):
            k = good & (m_det[j] == d) & np.isfinite(r)
            txt.append('detector %d: %.3f, scatter %.2f%% (%d)' % (d, np.median(r[k]), 148.26 * np.median(abs(r[k] - np.median(r[k]))), k.sum()))
        print('  my %s sum / archive flux   %s' % (label, '   '.join(txt)))
    print('archive listed error: median %.2f%% of the flux (from the fit alone: %.2f%%); fit quality median %.1f' % (100 * np.nanmedian(e / f), 100 * np.nanmedian(et / f), np.nanmedian(np.asarray(a['fit_ql'], float))))
    np.savetxt(os.path.join(out, 'archive_tool', name + '_tool.csv'), np.array([w, f, e, mj, fl, np.asarray(a['det_id'], float) if 'det_id' in a else np.zeros(n)]).T,
               delimiter=',', header='wave_um,flux_ujy,err_ujy,mjd,flags,det', comments='', fmt='%.6g,%.6g,%.6g,%.5f,%d,%d')


if __name__ == '__main__':
    main()
