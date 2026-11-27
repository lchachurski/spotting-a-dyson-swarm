# Test 08: TESS stars with their unused full-frame sectors added

| | |
|---|---|
| Idea | 1, flare reflex |
| Status | done |
| Dates | 14 November 2026 |
| Data | For the 901 TESS stars with curves that have at least one sector of 200-second full-frame data and no 2-minute data for it: their 2-minute light curves again, plus the TESS-SPOC full-frame light curves of those sectors, all from MAST |
| Cost | expected: 26 GB (21 GB of 2-minute files again, 4.7 GB of full-frame files), 35 to 45 minutes, search about 8 minutes; no money. Real: 25.5 GB in 25 minutes over two runs; search 8 minutes |
| Tool | `flarestack/flarestack.py batch --ffi`, `afterglow.py` |
| Result in one line | 901 stars got 3,836 full-frame sectors; 155 more of them are testable. More data moved many scores, in both directions: one flagged star (TIC 270491761) stopped passing the checks and a new one (TIC 420113351) started to. The search itself is in test 09. |

## 1. Question

Do the results change when every star gets all the data that exist for it?

In [test 06](test-06-fresh-sectors.md), section 5.8, only the flagged stars got their fresh sectors, and one of
them stopped passing the checks. A fair picture gives the fresh sectors to every star: others may gain a
score as well as lose one.

## 2. What each reading predicts

As in [test 02](test-02-tess-3169-stars.md). In addition:

- A star flagged by chance should lose its score when more flares are added.
- A star with a real step should keep or raise it.

## 3. Data

Counted from the archive's catalogue before the run (`extra/ffi_pilot/count_sectors.py`):

| | |
|---|---|
| TESS stars with curves | 3,496 |
| Unused full-frame sectors | 4,629 at 200 seconds, 1,290 at 10 minutes, 1,703 at 30 minutes |
| Stars with at least one unused 200-second sector | 1,165 |
| Of them left out as hot or with false flares | 264 |
| Stars run again | 901, with 10,839 sectors of 2-minute data and 3,947 full-frame sectors |
| Their gain in data | +36% at the median |
| Testable now | 641; of the other 260, about 215 should reach 12 usable big flares (*Worked out* from their present flare rate) |

Only the 200-second sectors are used. At 10 and 30 minutes a flare is a few points long, and the flare finder
was not reliable on such data ([test 05](test-05-kepler-3420-stars.md), section 5.1).

## 4. Method

As in test 02, with one addition to stage 1 (`--ffi`):

- The full-frame light curves of sectors without 2-minute data are read with the 2-minute ones. The
  TESS-SPOC files have the same layout.
- Each unbroken stretch of data is handled at its own sampling: the flare finder, the guard time after a
  flare and the number of points a bin needs. A stretch ends where the sampling changes.
- The bins stay 10 minutes wide, so a stretch at 200 seconds puts 3 points into a bin where a 2-minute stretch
  puts 5.

Checks made before the run:

- Six stars without full-frame sectors come out identical to their stored results, curves and numbers.
- The flares found in the fresh sectors of the flagged stars are the same 19 and 17 as with the pilot scripts.
- In sectors that have both kinds of data the same flares are found with the same heights
  (test 06, section 5.2).

Results go into `flarestack/out_v3/`: a copy of `out_v2/` in which the 901 stars are done again. The stars
left out of the search are those of [test 07](test-07-tess-second-catalogue.md), with the false-flare rule
applied again to the 901 from their new counts.

## 5. Results

### 5.1 The batch

Started at 11:54. Check at 12:08 on the first 423 stars done:

- 4 full-frame sectors added per star at the median (16 at most); 32% more days of data.
- 31% more flares at the median, and no star with fewer than before. Flares per day: 0.30 in the 2-minute
  data, 0.28 in the added 200-second data. The finder is about as sensitive in both.
- Stars with 12 or more usable big flares: 399, where 357 of the same stars had them before. Median gain: 3
  usable big flares.
- Dips per flare with the added data: 355 stars below 0.1, 57 between 0.1 and 0.3, 11 at 0.3 or more.
- The rotation period is the same within 2% for 350 of 391 stars.
- Machine at 12:08: 83% idle, no heat warning, 80 GB free.

Finished at 12:15: 901 stars in 21 minutes. 772 came through, with 3,247 full-frame files and 19.7 GB
streamed; 676 of them have 12 or more usable big flares, where 529 of the same stars had them before.

**129 stars failed, all for one reason.** For some stars the archive lists, among the full-frame light
curves, a multi-sector summary file (`..._s0056-s0069_..._dvt.fits`) under the number of its last sector.
The file lister took it for the light curve of that sector, and the reader stopped at the missing column.
No star came through with a wrong file: a star with such a file in its list could only fail. The lister now
takes single-sector light curves only. The 129 stars were run again at 12:16 and all came through (4 minutes).

All 901 stars together:

| | With full-frame sectors | Before |
|---|---|---|
| With curves | 897 | 901 |
| 12 or more usable big flares | 796 | 641 |
| Full-frame files read | 3,836 | 0 |
| Streamed | 25.5 GB in 25 minutes | |
| Failing the false-flare rule, all data counted | 25 | 0 (those had been left out before the run) |

Four stars had curves before and have none now (TIC 328778608, 367737788, 408593981, 198277669). Looked into
at 14:08: the tool takes a star's rotation period from the stretch of data where it is clearest. With the
full-frame stretches added, a different stretch won (for TIC 328778608, 1.92 days instead of 0.377; for TIC
198277669, 1.66 days instead of 5.41, which also switched the way its rotation is removed). After that too
few flares had clean data around them. These stars show different periods in different months; the tool
has one period per star.

### 5.2 What the added sectors did to the scores

The search over everything is in [test 09](test-09-tess-third-catalogue.md), section 5.3. Here: the same stars
before and after their full-frame sectors.

| | Short window (810 stars) | Long window (699 stars) |
|---|---|---|
| Change of score, median | −0.01 | +0.03 |
| Rose by more than 2 | 33 | 72 |
| Fell by more than 2 | 43 | 54 |
| Score that 99% of the stars stay below, before and after | 4.67 and 4.51 | 6.28 and 7.07 |
| The same for scores from chance alone | 2.94 and 2.83 | 3.22 and 3.21 |

- The 1,826 stars without full-frame sectors kept exactly their scores.
- There is no drift: the typical score did not move. But one star in eleven changed its short-window score by
  more than 2, and one in six its long-window score. The biggest flares of a star decide its score, and a third
  more data brings a different set of biggest flares.
- Among the stars that moved: TIC 270491761 from passing to not repeatable; TIC 159510452 from 5.80 to 4.09;
  TIC 420113351 from 5.13 to 8.19; TIC 404393507 from 0.37 to 7.99 (fails a check).
- The highest chance score also moved: TIC 161172848 went from −0.45 to 6.17 with one added sector, which
  lifted the threshold from 6.02 to 6.67.
- **The moves come from the added flares, not from a changed rotation period** (checked at 14:08). Of the 725
  stars that kept their period and the way their rotation is removed, 22% moved by more than 2 in at least
  one window; of the 78 whose period changed, 27%. The way of removing the rotation changed for 8 of 839
  stars. The flagged stars all kept theirs.

## 6. What it rules out, and what it cannot

- It rules out reading a score of 6 to 8 from a dozen flares as a stable property of a star. Such scores
  come and go when a third more data arrive.
- A real step, the same after every big flare, should keep its score or raise it as flares are added. That is
  now a test every flagged star can be put to whenever TESS returns to it.
- It cannot say more about TIC 176980970, which has no usable full-frame sectors.

## 7. Open points

- The 10-minute and 30-minute sectors stay unused.
- One rotation period per star: for stars whose period differs from month to month, adding data can change
  the period the tool picks (78 of 810 stars) and, rarely, cost the star its curves (4 of 901).
- Stars that had too few flares for curves (16,541) were not run again, though some would cross the line with
  their fresh sectors.

## 8. How to reproduce

    cd flarestack
    .venv/bin/python extra/ffi_pilot/count_sectors.py .           # which stars have unused sectors
    cp -R out_v2 out_v3                                           # then delete the files of the stars in targets_ffi.txt
    caffeinate -i .venv/bin/python flarestack.py batch --mission tess --ffi --list targets_ffi.txt --out out_v3
    .venv/bin/python flarestack.py report --out out_v3
    .venv/bin/python afterglow.py out_v3 --skip out_v3/left_out.txt

## 9. Corrections and changes

- **14 Nov, 12:27.** The summary table of `out_v3/` had rows in two column layouts: the batch appended rows
  with two new columns (`files_ffi`, `n_dips`) under the old header, and stars run again were listed twice.
  The first report from it was nonsense and was thrown away. The tool now brings the table into the present
  layout, one row per star, before a batch and before a report (`tidy_summary`). A spot check of every 40th
  row against its result file found no mismatch.
- **14 Nov, 12:15.** The file lister took multi-sector summary files for light curves; 129 stars failed and were
  run again after the fix (5.1). The count of unused 200-second sectors in section 3 (4,629, and 3,947 for the
  901 stars) includes such files and is somewhat too high.

## 10. Sources

- [MAST](https://mast.stsci.edu/): the 2-minute light curves and the TESS-SPOC full-frame light curves.
