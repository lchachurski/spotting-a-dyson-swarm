#!/usr/bin/env python3
"""infrared_all.py: the WISE and NEOWISE single exposures of every star of the final search (test 15 of idea 1).

    cd flarestack
    .venv/bin/python -I extra/infrared_all.py positions                 # where the stars are: MAST's TIC catalogue, about 1 MB
    .venv/bin/python -I extra/infrared_all.py fetch [--batch 50] [--part 0/2] [--limit N]
                                                                         # the exposures; can be stopped and started again
    .venv/bin/python -I extra/infrared_all.py pack                      # one table: data_ir/all/exposures.npz

The stars: the 2,678 TESS and 2,236 Kepler flare stars of the final search (out_v3/stage2_repaired.csv,
out_kepler/stage2_repaired.csv). Their positions and proper motions come from the TESS Input Catalog at MAST (asked by TIC
number, or by KIC number for the Kepler stars; positions for the year 2000).

The exposures: the NASA/IPAC Infrared Science Archive (IRSA, public, no account). One request holds a small table of
positions (a batch of stars) and returns every single exposure within 6 arc seconds of them, from one of four tables:
NEOWISE 2013 to 2024 (3.4 and 4.6 micrometres) and the three phases of WISE in 2010 and 2011 (12 and 22 micrometres as well
while the coolant lasted). A star that moves more than 5 arc seconds over a table's years is sent at several epochs, so that
it is never more than 2.5 arc seconds from one of them. `pack` keeps the exposures within 3 arc seconds of where the star
was at the time of the exposure, one row per star and exposure, and adds the time at the solar system's centre of mass
(column bmjd, a modified Julian date in TDB), which is the clock of the TESS and Kepler light curves.

Downloads go to data_ir/positions and data_ir/all (not in the repository) and are read as plain numbers only.
The run of 3 December 2026 (fetch --batch 200): 100 files, 376 MB, 3,245,914 rows, 67 minutes.
"""
import csv, json, math, os, subprocess, sys, time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POS = os.path.join(HERE, 'data_ir', 'positions'); ALL = os.path.join(HERE, 'data_ir', 'all')
MAST = 'https://mast.stsci.edu/api/v0/invoke'
TAP = 'https://irsa.ipac.caltech.edu/TAP/sync'
RADIUS = 6.0                                    # arc seconds, the request
KEEP = 3.0                                      # arc seconds, around the star's place at the time of the exposure (pack)
COMMON = 'mjd, ra, dec, w1mpro, w1sigmpro, w1rchi2, w2mpro, w2sigmpro, w2rchi2, qual_frame, qi_fact, saa_sep, moon_masked, cc_flags, nb, na'
TABLES = (('neowiser_p1bs_psd', COMMON, (2013.95, 2024.58)),
          ('allsky_4band_p1bs_psd', COMMON + ', w3mpro, w3sigmpro, w3rchi2, w4mpro, w4sigmpro, w4rchi2', (2010.02, 2010.60)),
          ('allsky_3band_p1bs_psd', COMMON + ', w3mpro, w3sigmpro, w3rchi2', (2010.60, 2010.75)),
          ('allsky_2band_p1bs_psd', COMMON, (2010.75, 2011.09)))


def ids(mission):
    p = os.path.join(HERE, 'out_v3' if mission == 'tess' else 'out_kepler', 'stage2_repaired.csv')
    return sorted({int(r['id']) for r in csv.DictReader(open(p))})


def positions():
    os.makedirs(POS, exist_ok=True)
    out = []
    for mission, key in (('tess', 'ID'), ('kepler', 'KIC')):
        want = ids(mission); got = {}
        for a in range(0, len(want), 300):
            chunk = want[a:a + 300]; path = os.path.join(POS, 'tic_%s_%04d.json' % (mission, a // 300))
            if not os.path.exists(path):
                req = {'service': 'Mast.Catalogs.Filtered.Tic.Rows', 'format': 'json',
                       'params': {'columns': 'ID,ra,dec,pmRA,pmDEC,Tmag,KIC,GAIA,disposition', 'filters': [{'paramName': key, 'values': [str(i) for i in chunk]}]}}
                r = subprocess.run(['curl', '-s', '-m', '300', '--max-filesize', '20000000', MAST, '--data-urlencode', 'request=' + json.dumps(req), '-o', path + '.part'])
                if r.returncode != 0:
                    sys.exit('MAST did not answer (curl exit %d)' % r.returncode)
                os.replace(path + '.part', path); time.sleep(1)
            d = json.load(open(path, encoding='utf-8', errors='replace'))
            if d.get('status') != 'COMPLETE':
                sys.exit('MAST answered with status %r for %s' % (d.get('status'), path))
            for row in d['data']:
                k = int(row['ID'] if key == 'ID' else row['KIC'])
                if row.get('ra') is None or row.get('dec') is None:
                    continue
                # An entry marked SPLIT or DUPLICATE in the catalogue (a star that Gaia resolved into two, mostly) still carries the
                # position at which the star was observed, which is all that is needed here. A plain entry wins over a marked one.
                t = float(row['Tmag']) if row.get('Tmag') is not None else 99.0
                rank = (1 if row.get('disposition') else 0, t)
                if k not in got or rank < got[k][7]:
                    got[k] = (int(row['ID']), float(row['ra']), float(row['dec']), float(row['pmRA'] or 0.0), float(row['pmDEC'] or 0.0), t, row.get('pmRA') is not None, rank)
        miss = [i for i in want if i not in got]
        print('%s: %d stars wanted, %d found, %d not found%s' % (mission, len(want), len(got), len(miss), (': ' + ' '.join(map(str, miss[:12]))) if miss else ''))
        out += [(mission, i) + got[i][:7] for i in want if i in got]
        marked = sum(1 for i in want if i in got and got[i][7][0]); print('   of these, marked SPLIT or DUPLICATE in the catalogue: %d' % marked)
    with open(os.path.join(POS, 'positions.csv'), 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['k', 'mission', 'id', 'tic', 'ra2000', 'dec2000', 'pmra_mas', 'pmdec_mas', 'tmag', 'has_pm'])
        for k, o in enumerate(out):
            w.writerow([k, o[0], o[1], o[2], '%.7f' % o[3], '%.7f' % o[4], '%.3f' % o[5], '%.3f' % o[6], '%.3f' % o[7], int(o[8])])
    pm = sorted(math.hypot(o[5], o[6]) for o in out)
    print('written positions.csv: %d stars; proper motion: middle %.0f mas a year, 95%% below %.0f, highest %.0f; without a proper motion: %d' % (
        len(out), pm[len(pm) // 2], pm[int(0.95 * len(pm))], pm[-1], sum(1 for o in out if not o[8])))


def load_positions():
    return [dict(r) for r in csv.DictReader(open(os.path.join(POS, 'positions.csv')))]


def place(s, year):
    """Right ascension and declination (degrees) of the star in a given year."""
    dt = year - 2000.0; dec = float(s['dec2000']) + float(s['pmdec_mas']) * dt / 3.6e6
    return float(s['ra2000']) + float(s['pmra_mas']) * dt / 3.6e6 / max(math.cos(math.radians(float(s['dec2000']))), 1e-6), dec


def fetch(batch, part, limit):
    os.makedirs(ALL, exist_ok=True)
    stars = load_positions()
    if limit:
        stars = stars[:limit]
    batches = [stars[a:a + batch] for a in range(0, len(stars), batch)]
    log = open(os.path.join(ALL, 'fetch.log'), 'a')
    t00 = time.time(); done = 0; total_b = 0
    for ib, bt in enumerate(batches):
        if part and ib % part[1] != part[0]:
            continue
        for table, cols, (y0, y1) in TABLES:
            path = os.path.join(ALL, '%s_n%d_b%04d.csv' % (table, batch, ib))
            if os.path.exists(path):
                continue
            up = path + '.tbl'
            with open(up, 'w') as f:
                f.write('|    k     |        ra        |       dec        |\n|   long   |      double      |      double      |\n')
                for s in bt:
                    move = math.hypot(float(s['pmra_mas']), float(s['pmdec_mas'])) / 1000.0 * (y1 - y0)          # arc seconds over the table's years
                    n = max(1, int(math.ceil(move / 5.0)))                                                   # epochs so that the star is never more than 2.5 arc seconds from one of them
                    for j in range(n):
                        ra, dec = place(s, y0 + (j + 0.5) * (y1 - y0) / n)
                        f.write(' %9d %17.9f %17.9f\n' % (int(s['k']), ra, dec))
            q = ("SELECT u.k, %s FROM %s AS w, TAP_UPLOAD.pos AS u WHERE CONTAINS(POINT('ICRS', w.ra, w.dec), CIRCLE('ICRS', u.ra, u.dec, %.7f)) = 1"
                 % (', '.join('w.' + c.strip() for c in cols.split(',')), table, RADIUS / 3600))
            ok = False
            for attempt in range(4):
                t0 = time.time()
                r = subprocess.run(['curl', '-s', '-m', '1800', '--max-filesize', '600000000', '-o', path + '.part', '-F', 'UPLOAD=pos,param:table.tbl', '-F', 'table.tbl=@' + up,
                                    '-F', 'FORMAT=CSV', '-F', 'QUERY=' + q, TAP])
                head = open(path + '.part', 'rb').read(200).decode('utf-8', 'replace') if os.path.exists(path + '.part') else ''
                if r.returncode == 0 and head.startswith('k,'):
                    ok = True; break
                msg = 'batch %d %s attempt %d failed: curl exit %d, answer begins %r' % (ib, table, attempt + 1, r.returncode, head[:120].replace('\n', ' '))
                print(msg, flush=True); log.write(msg + '\n'); log.flush()
                time.sleep(30 * (attempt + 1))
            if not ok:
                sys.exit('giving up on batch %d, table %s; start again later, finished files are kept' % (ib, table))
            os.replace(path + '.part', path); os.remove(up)
            size = os.path.getsize(path); rows = sum(1 for _ in open(path, 'rb')) - 1; total_b += size
            msg = '%s batch %4d of %d (%d stars) %-22s %7d rows %8.2f MB %6.1f s' % (time.strftime('%H:%M:%S'), ib, len(batches), len(bt), table, rows, size / 1e6, time.time() - t0)
            print(msg, flush=True); log.write(msg + '\n'); log.flush()
            time.sleep(1)
        done += 1
    print('finished: %d batches in %.0f minutes, %.1f MB' % (done, (time.time() - t00) / 60, total_b / 1e6), flush=True)


def pack():
    """One row per star and exposure, sorted by star and time, with the time moved to the solar system's centre of mass."""
    import numpy as np
    from astropy.utils import iers
    iers.conf.auto_download = False                                      # no download: leap seconds and the Earth's orbit are built in
    from astropy.time import Time
    from astropy.coordinates import get_body_barycentric, solar_system_ephemeris
    stars = load_positions(); S = {int(s['k']): s for s in stars}
    NUM = (('w1', 'w1mpro'), ('e1', 'w1sigmpro'), ('c1', 'w1rchi2'), ('w2', 'w2mpro'), ('e2', 'w2sigmpro'), ('c2', 'w2rchi2'), ('w3', 'w3mpro'), ('e3', 'w3sigmpro'),
           ('w4', 'w4mpro'), ('e4', 'w4sigmpro'), ('qual', 'qual_frame'), ('qi', 'qi_fact'), ('saa', 'saa_sep'), ('nb', 'nb'), ('na', 'na'))
    parts = []; nall = nfar = nsame = 0

    def num(r, key):
        try:
            return float(r[key])
        except (KeyError, TypeError, ValueError):
            return float('nan')
    for name in sorted(os.listdir(ALL)):
        if not name.endswith('.csv'):
            continue
        ti = [i for i, t in enumerate(TABLES) if name.startswith(t[0])]
        if not ti:
            continue
        # A fast star is sent at several epochs and its exposures come back once per epoch; and two detections can lie within
        # 3 arc seconds of the star in one frame. Per star and frame the detection nearest to the star's place is kept.
        best = {}
        for r in csv.DictReader(open(os.path.join(ALL, name), encoding='utf-8', errors='replace')):
            nall += 1
            try:
                k = int(r['k']); mjd = float(r['mjd']); ra = float(r['ra']); dec = float(r['dec'])
            except (KeyError, TypeError, ValueError):
                continue
            if k not in S:
                continue
            pra, pdec = place(S[k], 2000.0 + (mjd - 51544.5) / 365.25)
            sep = 3600 * math.hypot((ra - pra) * math.cos(math.radians(pdec)), dec - pdec)
            if sep > KEEP:
                nfar += 1; continue
            key = (k, round(mjd, 6))
            if key in best:
                nsame += 1
                if best[key][0] <= sep:
                    continue
            best[key] = (sep, r)
        cols = {a: [] for a in ('k', 'mjd', 'sep', 'moon', 'cc') + tuple(a for a, _ in NUM)}
        for (k, mjd), (sep, r) in best.items():
            cols['k'].append(k); cols['mjd'].append(float(r['mjd'])); cols['sep'].append(sep)
            for a, c in NUM:
                cols[a].append(num(r, c))
            cols['moon'].append((r.get('moon_masked') or '')[:4]); cols['cc'].append((r.get('cc_flags') or '')[:4])
        part = {a: np.array(v, dtype='S4' if a in ('moon', 'cc') else np.int32 if a == 'k' else np.float64 if a == 'mjd' else np.float32) for a, v in cols.items()}
        part['table'] = np.full(len(part['k']), ti[0], np.int8)
        parts.append(part)
    arr = {a: np.concatenate([p[a] for p in parts]) for a in parts[0]}
    o = np.lexsort((arr['mjd'], arr['k']))
    arr = {a: v[o] for a, v in arr.items()}
    # The time at the solar system's centre of mass (TDB), as TESS and Kepler give theirs: the exposure's UTC time moved to TDB
    # (69 seconds in 2020) plus the light's travel time from the Earth's centre to the centre of mass along the star's direction
    # (up to 8.3 minutes either way). The telescope's own place around the Earth (under 0.03 seconds) is left out.
    ra = np.radians(np.array([float(S[int(k)]['ra2000']) for k in arr['k']])); de = np.radians(np.array([float(S[int(k)]['dec2000']) for k in arr['k']]))
    t = Time(arr['mjd'], format='mjd', scale='utc')
    with solar_system_ephemeris.set('builtin'):
        e = get_body_barycentric('earth', t)
    ltt = (e.x.to_value('au') * np.cos(de) * np.cos(ra) + e.y.to_value('au') * np.cos(de) * np.sin(ra) + e.z.to_value('au') * np.sin(de)) * 499.004784
    arr['bmjd'] = t.tdb.mjd + ltt / 86400.0
    np.savez_compressed(os.path.join(ALL, 'exposures.npz'), **arr)
    mis = np.array([S[int(k)]['mission'] for k in np.unique(arr['k'])])
    print('rows read %d; farther than %.0f arc seconds from the star: %d; second rows of one star and frame: %d; exposures kept: %d' % (nall, KEEP, nfar, nsame, len(arr['k'])))
    print('stars with exposures: %d of %d (TESS %d, Kepler %d)' % (len(mis), len(stars), int((mis == 'tess').sum()), int((mis == 'kepler').sum())))
    for i, t_ in enumerate(TABLES):
        m = arr['table'] == i
        print('   %-22s %8d exposures of %4d stars, MJD %.1f to %.1f' % (t_[0], int(m.sum()), len(np.unique(arr['k'][m])), arr['mjd'][m].min() if m.any() else float('nan'), arr['mjd'][m].max() if m.any() else float('nan')))
    print('   time moved to the centre of mass: TDB minus UTC %.3f to %.3f s, light travel time %.1f to %.1f s' % (
        ((t.tdb.mjd - arr['mjd']) * 86400).min(), ((t.tdb.mjd - arr['mjd']) * 86400).max(), ltt.min(), ltt.max()))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    arg = sys.argv[2:]

    def opt(name, default):
        return arg[arg.index(name) + 1] if name in arg else default
    if cmd == 'positions':
        positions()
    elif cmd == 'fetch':
        p = opt('--part', '')
        fetch(int(opt('--batch', 50)), tuple(int(x) for x in p.split('/')) if p else None, int(opt('--limit', 0)))
    elif cmd == 'pack':
        pack()
    else:
        sys.exit(__doc__)
