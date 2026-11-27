# flarestack

Tests the "flare reflex" idea on public Kepler and TESS data: after a star's big flares, does it sit
a fixed amount brighter than normal for a few hours and then drop back?

Everything runs on this computer. Data come from the public MAST archive over HTTPS.
No accounts, no cloud jobs, no AI calls.

## Use

    cd flarestack
    .venv/bin/python flarestack.py targets --min-flares 20 --out targets_min20.txt   # star list from the Yang+ 2023 catalogue
    caffeinate -i .venv/bin/python flarestack.py batch --mission tess --list targets_all.txt --out out_v2   # resumes; skips stars done
    .venv/bin/python flarestack.py report --out out_v2          # what the stars did, in a few lines
    .venv/bin/python afterglow.py out_v2                        # the search itself; seconds to minutes, no download
    .venv/bin/python afterglow.py out_v2 --show 273589987       # one star: numbers and a picture
    .venv/bin/python vet.py out_v2 --id 270491761               # second look at a star the search flagged; downloads that star again
    .venv/bin/python extra/skipped_flares.py out_v2 --id 270491761   # big flares the search never used; all flares by peak height
    .venv/bin/python extra/danger_level.py out_v2 --id 270491761     # rough physics: what each flare would do to a panel
    .venv/bin/python flarestack.py batch --mission kepler --cadence long --list targets_kepler.txt --out out_kepler --cache data_kepler   # Kepler, 30-minute data
    .venv/bin/python extra/kepler_temperatures.py out_kepler        # marks hot Kepler stars, writes out_kepler/hot_stars.txt
    .venv/bin/python afterglow.py out_kepler --skip out_kepler/hot_stars.txt --reuse    # leave them out, from the stored rows; without --reuse it searches again
    .venv/bin/python flarestack.py star --mission kepler --id 9726699 --plot    # one star by hand
    .venv/bin/python extra/dips_check.py out_v2 --rest --append      # false flares: the flare finder on each curve turned upside down
    .venv/bin/python flarestack.py batch --mission tess --ffi --list targets_ffi.txt --out out_v3   # also read 200-second full-frame sectors that have no 2-minute data
    .venv/bin/python afterglow.py out_v3 --skip out_v3/left_out.txt  # the search that stands: all TESS stars, hot stars and false-flare stars left out
    .venv/bin/python extra/recheck.py out_v3 --n 12                  # repeat a dozen stars on one core and compare every number
    .venv/bin/python extra/slide_check.py out_v3                     # second-look aid: is the light sliding away during the step? (not a check of the search)
    .venv/bin/python extra/machine_check.py                          # processor load, heat warnings, memory, disk, graphics chip
    .venv/bin/python flarestack.py clean                        # delete downloaded files, keep results

`batch` can be stopped and restarted; it skips stars already done. `caffeinate -i` keeps the Mac awake.
Rebuild the environment with
`uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python numpy scipy astropy matplotlib`.

## Stage 1: `flarestack.py`

For each star:

1. Download every 2-minute TESS light curve (or Kepler 1-minute files).
2. Find flares: at least 3 points in a row more than 3 sigma above a running median.
3. Remove the star's own slow changes. Fast rotators (period up to 2.5 days) are compared with themselves
   1 to 6 rotations earlier and later. The half day after each big flare is never used as comparison data,
   so neither an afterglow nor a step can leak into it.
4. Cut out the hours around each of the star's biggest isolated flares, lined up on the flare peak, and
   subtract a straight line or gentle curve fitted to the hours before the flare and the hours after the
   test window. Two window sets: `short` tests 0-4 h after the peak, `long` tests 0-12 h.
5. Do the same at 4,000 random moments with no flare. 150 of those curves are saved as the star's noise.
6. Add a fake step, rerun steps 3-4, and record the share that survives (`rec`).

Saved per star: `<mission>_<id>.json` (summary) and `.npz` (the curves, the noise curves, and each flare's
start, peak, end, height and energy).

## Stage 2: `afterglow.py`

The natural fade after a flare is modelled as the standard flare shape scaled to each flare, plus a slow
tail that grows with flare energy, plus a slow tail common to all flares. The search asks whether adding
a level step that ends at some time H after the peak, the same after every flare, improves the fit.

Five checks against mistaking an ordinary fade for a step. A star is a `candidate` only if it passes all:

1. Score. The improvement is compared with what the same fit finds in the star's no-flare curves, taken where
   possible at the same rotation phase as each flare (`same_phase_noise_*`). That gives the score (`z_*`).
   The threshold is 5, or half a point above the highest score chance alone reached in that run.
2. Level (`level_*`). The extra light must be about as strong at the start of the step as at its end.
3. Not tied to rotation. A step that ends just after a whole number of turns of the star fails.
4. The same every time (`same_every_time_*`). The flares are split into a smaller and a bigger half. The step
   has to appear in both at a similar size; a natural fade grows with flare size and fails. Needs 12 flares.
5. Repeatable (`repeatable_*`). The same, with the flares split into an earlier and a later half.

Fake steps of known size are added to the real curves to find the smallest one that passes all five
(`found_<H>h_ppm`, as it would be at the star).

`stage2.csv` columns: `z_short`, `z_long` = score in each window set; `zc_*` = score of one chance-only
draw; `end_*_h`, `step_*_ppm` = the best-fitting step; `z_small_*`, `z_big_*`, `step_small_*`, `step_big_*`
= the same for the two halves; `found_<H>h_ppm` = smallest fake step lasting H hours after the peak that
would have been found.

Each star has its own fixed stream of random numbers, so a rerun gives the same scores, and `--show` prints
the same numbers as the table. The search runs on 8 processor cores by default (`--workers`); the numbers do
not depend on how many. Measured: 121 stars in 29 s with 8 workers, 140 s with one, the same table both times.

`--skip FILE` leaves the listed stars out. `--reuse` does not search again: it takes the rows of the last
search from `stage2.csv`. A star's row depends only on its own data, its own random numbers and the threshold,
so this is exact as long as leaving stars out does not move the threshold. It refuses when the threshold
would move, and when results in the folder are newer than the table. Checked on 14 Kepler stars against a
real search: same printout, same table byte for byte, in 0.1 s instead of 16 s.

## Stage 3: `vet.py`

A star flagged as `candidate` by stage 2 is not a detection. It gets a second look, by hand, one star at a time.

The search only ever sees a star's biggest flares. `vet.py` asks whether the same step follows the smaller
flares too. If it does, the step follows every flare, which no afterglow does. If it does not, nothing is
settled: an afterglow shrinks with the flare, and a reflex is expected to do nothing below some danger level,
so both leave the smaller flares without a step. `vet.py` downloads
the star again (about 2 MB per TESS sector, deleted afterwards), puts all its flares in three groups by energy
and measures, for every flare, the brightness inside the flagged step minus the brightness in the three hours
after it. It then adds a fake step of the flagged size after every flare and measures again: the change in the
smaller flares' number is what a real step would put there.

It prints one of three verdicts: the smaller flares show the step too, they fall short of it by at least
2 sigma (not settled, see above), or they cannot tell. It also prints the average brightness hour by hour for
the three groups, all usable flares in groups by energy with two fits ("growing with flare size" and "switched
on above one size"), and how strong the star's afterglow is compared with the other stars of the run. A picture goes to `<out>/<mission>_<id>_vet.png`.

## Results so far (13 November 2026)

The full account, with the reasoning and the corrections, is in [`../notes/idea-1-flare-reflex/`](../notes/idea-1-flare-reflex/README.md).
Printed summaries of the run on 3,169 stars: `report_3169_stars.txt` and `search_3169_stars.txt`.

- **GJ 1243** (`out/`, Kepler and TESS): scores 1.42 and 0.56, far below the threshold. Ordinary afterglow, no step.
  The search finds a fake 6-hour step again from 0.2% in the Kepler data and from 0.05% in the TESS data.
- **3,169 TESS stars** (`out_v2/`): the 518 stars with 20 or more flares in the Yang+ 2023 catalogue (21 GB,
  about 40 minutes) and the 2,651 with 5 to 19 (44 GB, 77 minutes). 2,161 have curves, 1,004 have too few
  flares, 4 could not be fetched. 261,240 flares found, 37,384 big isolated flares averaged. Typical extra
  brightness after a big flare: +0.17% at 0.5-2 h after the peak, +0.08% at 2-4 h, +0.05% at 3-8 h, +0.01% at
  8-12 h; stronger after bigger flares in 85% of stars.
- **Search** (`afterglow.py out_v2`, about 25 minutes, 2,158 stars): chance alone reached 5.8, so the threshold
  was 6.3. 36 stars scored above it: 14 not the same after smaller and bigger flares, 11 too few flares,
  7 not level, 2 not repeatable, and 2 passed all five checks (TIC 176980970 and TIC 270491761). A third,
  TIC 159510452, passes checks 2-5 with a score of 5.8, level with the best chance result. In an earlier run
  with other random numbers chance reached 4.8, the threshold was 5.3 and all three passed.
- **Second look** (`vet.py`) at those three: no step after their smaller flares. They fall short of a real
  step of the flagged size by 4.9, 3.7 and 2.7 sigma. That fits an afterglow and it fits a reflex with a
  danger level, so it settles nothing. Sorted by flare size, "on above one size" and "grows with size" fit
  the 25 to 56 usable flares per star about equally well.
- **Where the three stand:** not confirmed and not explained in detail. Reasons to doubt a swarm: they are the
  extremes of 1,723 stars; the extra light is ordinary in size (one star in three or four has an afterglow
  at least as strong in the same hours) and only its shape was flagged, from a dozen noisy flares each;
  TIC 159510452 scores at the chance level; the step of TIC 176980970 ends at 7.5 h, half of its 14.7-hour
  rotation (a hint only: with 17 trial end times, landing on a quarter or half turn by luck is about 1 in 10). What would settle it: more big flares from the same stars, or the colour of the extra light.
- **Fake steps found again** (stars with at least 12 usable flares): lasting 3 h after the peak, at 0.1% or
  smaller in 394 of 1,722 stars, 0.2% in 832, 0.5% in 1,387; lasting 6 h, 256 / 665 / 1,131 of 1,401;
  lasting 2.5 h, 246 / 583 / 1,094 of 1,722; lasting 2 h, found at any size in 359 of 1,722; lasting 1.5 h, never.
- **Since then (14 November):** the 10,341 catalogue stars with 1 to 4 flares and 3,420 Kepler flare stars
  were run. No new flagged TESS star; in Kepler, with hot stars left out, two stars pass the checks (one
  afterglow, one at the threshold). The numbers are in the notes, tests 04 and 05, and in
  `search_all_stars.txt`, `search_kepler.txt` and `search_kepler_without_hot.txt`.

## Is everything from one version of the code? (checked 13 November 2026)

Yes. All result files in `out_v2/` carry version 2 and were made by the same analysis code. The changes made
after the first batch were: the way `batch` replaces its workers, the formatting of one summary column, a fix
for a crash on stars where a flare class had no usable flare (the 12 stars it had dropped were rerun), and
fixed random numbers per star in stage 2 (stage 2 was rerun on every star after that).

Rerunning 12 stars from scratch (5 from each batch and the two flagged ones) gave their saved curves and
summaries back exactly. Recomputing the search numbers of 28 stars gave the saved table back exactly.

## Limits

- A step that ends within about 2.5 hours of the flare's peak cannot be tested: the flare itself is still bright.
- Stars with fewer than 12 usable big flares cannot be split in two, so they can score high but never be candidates.
- Steps longer than about 11 hours fall outside the window.
- The score is calibrated on noise, not on every way a natural fade can differ from the model. A high
  score means "look at this star", not a detection.
- The automatic checks can pass an ordinary afterglow. It happens when few flares are averaged, or when a
  star's big flares are all about the same size, so that "the same after smaller and bigger flares" cannot fail.
  Stage 3 exists for those stars.
- Stage 3 cannot tell a reflex with a danger level from an afterglow. It only shows whether a step follows
  every flare.
- The rotation check only looks at whole turns of the star. A step that ends at half a turn is not caught by it.
- TESS pixels are large; a neighbouring star's flares or eclipses can contaminate a target.

## Disk, memory and where the data go

- `batch` deletes each star's files after use, sweeps leftovers at start and end, and stops by itself when
  the disk has less than `--min-free-gb` (default 2) free. Peak disk use is under 1 GB. It empties the cache
  folder, including files a `star` run left there.
- Use `--workers 8`. A worker spends 98% of its time waiting for the archive (one catalogue question and a
  handful of small files per star) and 2% calculating. Measured on 13 November: 4 workers took in 12 MB/s, 8
  workers 18 MB/s, and the run went 1.7 times faster. An earlier note here said the download link was the
  limit; it is the waiting, so more workers help until the link is full.
- What the waiting is, measured on 14 November from Poland (files sit in a US data centre, 0.14 s per round
  trip): the catalogue question takes 0.66 s per star, but 1.05 s for 50 stars asked at once; a 2 MB file
  takes 1.42 s on a fresh connection and 0.87 s on one kept open. The tool still asks star by star and opens
  a fresh connection per file. Both are to be fixed when no batch is running.
- With 8 workers the Wi-Fi link became the limit (18 MB/s on a link with a nominal rate of 300 Mbit/s). A
  cable would help only if the internet line is faster than that.
- A light-curve file holds 20 columns and the tool uses 3, which is 16% of the bytes. They are stored row by
  row, so the whole file has to be fetched.
- Memory is not a concern at 8 workers (18 GB machine, under half in use). On a nearly full disk the swap
  files macOS adds can matter: on 13 November two of them took the last 2 GB.
- To keep the raw files, mount a big disk or NAS and add `--keep --cache /Volumes/<share>/flarestack-data`.
  All 13,510 catalogue stars are about 190 GB.
- Measured on 13 November: 518 stars, 21 GB, 40 minutes; 2,651 stars, 44 GB, 77 minutes (9.6 MB/s).
  Estimated from MAST sector counts: the 10,341 stars with 1-4 catalogued flares are 128 GB, about 4 hours
  at that speed and 8 at the slowest speed seen that day (4.4 MB/s).
