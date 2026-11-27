# Test 04: the remaining 10,341 TESS stars

| | |
|---|---|
| Idea | 1, flare reflex |
| Status | done |
| Dates | 13 November 2026 onwards |
| Data | TESS 2-minute light curves for the 10,341 stars of the Yang and others 2023 catalogue with 1 to 4 recorded flares |
| Cost | expected before the run: about 128 GB streamed and deleted, 4 to 8 hours. Real: 98 GB, about 2 hours 20 minutes of running spread over 23:00 to 01:25 with three restarts, then 9 minutes of search on 8 cores; no money |
| Tool | `flarestack/flarestack.py` version 2, `flarestack/afterglow.py`, `flarestack/vet.py` |
| Result in one line | 448 more testable stars and no new flagged star. The whole catalogue is done: the two flagged stars of test 02 remain the only ones. |

## 1. Question

The same as [test 02](test-02-tess-3169-stars.md), on the rest of the catalogue.

## 2. What each reading predicts

As in test 02.

## 3. Data

| Catalogued flares | Stars |
|---|---|
| 4 | 783 |
| 3 | 1,216 |
| 2 | 2,064 |
| 1 | 6,278 |

The list (`targets_1to4.txt`) is ordered with the most-flaring stars first, so the stars most likely to be
testable are done first and the run can be stopped at any time.

*Guess:* about 1 star in 15 will have 12 usable big flares, some 600 stars. In test 02 the share fell from
81% (15 to 19 catalogued flares) to 20% (5 catalogued flares); this continues that trend downward.

## 4. Method

As in test 02. After the batch: `report`, then the search over all stars together, then `vet.py` on every
star marked as candidate and on any star that passes checks 2 to 5 with a score above 5.

Adding stars changes the threshold, because it follows the highest chance-only score of the whole run. Scores
of stars already done do not change.

## 5. Results

### 5.1 This batch

| | |
|---|---|
| Stars | 10,341 |
| With curves | 826 (8%) |
| With 12 usable big flares | 448 (4%), against the guess of 1 in 15 |
| Flares found | 154,131 |
| Streamed | 98 GB |

### 5.2 The whole catalogue, searched together

13,510 stars: 2,987 with curves, about 10,500 with too few flares, 21 that could not be fetched (no 2-minute
light curve listed, or a listed file missing).

Search over 2,972 stars. Chance alone reached 5.8, threshold 6.3. Scores with real flares: median 0.5, 90%
below 3.0, 99% below 5.9, highest 17.5. 41 stars above the threshold:

| What became of them | Stars |
|---|---|
| Not the same after smaller and bigger flares | 15 |
| Too few big flares to split in two | 12 |
| Not level | 9 |
| Not repeatable | 3 |
| Passed every check | 2: TIC 176980970 and TIC 270491761, the same two as in test 02 |

Fake steps found again:

| Step lasts | ≤0.05% | ≤0.1% | ≤0.2% | ≤0.5% | ≤1% | Never | Stars with 12 usable flares |
|---|---|---|---|---|---|---|---|
| 1.5 h | 1 | 2 | 4 | 4 | 7 | 2,149 | 2,157 |
| 2.0 h | 23 | 70 | 148 | 329 | 447 | 1,657 | 2,157 |
| 2.5 h | 83 | 323 | 732 | 1,355 | 1,639 | 418 | 2,157 |
| 3.0 h | 152 | 485 | 1,000 | 1,691 | 1,936 | 146 | 2,157 |
| 4.0 h | 43 | 193 | 610 | 1,241 | 1,489 | 132 | 1,708 |
| 6.0 h | 80 | 301 | 764 | 1,322 | 1,499 | 149 | 1,708 |
| 8.0 h | 92 | 347 | 851 | 1,350 | 1,476 | 183 | 1,708 |
| 10.0 h | 102 | 352 | 855 | 1,322 | 1,450 | 210 | 1,708 |

Typical extra brightness after a big flare over all 2,987 stars: +0.16% at half an hour to 2 hours, +0.07% at
2 to 4 hours, +0.04% at 3 to 8 hours, +0.01% at 8 to 12 hours.

## 6. What it rules out, and what it cannot

As in test 02, now for 2,157 testable stars instead of 1,722: a step of 0.2% lasting 3 hours would have been
found in 46% of them, one of 0.5% in 78%.

## 7. Open points

None new. The two flagged stars are those of [test 03](test-03-three-flagged-stars.md).

## 8. How to reproduce

    cd flarestack
    .venv/bin/python flarestack.py targets --min-flares 1 --max-flares 4 --out targets_1to4.txt
    caffeinate -i .venv/bin/python flarestack.py batch --mission tess --list targets_1to4.txt --out out_v2
    .venv/bin/python flarestack.py report --out out_v2
    .venv/bin/python afterglow.py out_v2

## 9. Corrections and changes

- **14 Nov, 11:37.** The counts of stars searched and testable in this note include stars hotter than 6,500 K
  and stars whose "flares" are eclipses or crests of a regular swing. About a fifth of the testable stars are
  affected. The cleaned search is in [test 07](test-07-tess-second-catalogue.md), sections 5.8 and 5.9. The
  flagged stars are unchanged.

- **13 Nov, 23:55.** Restarted with 8 workers instead of 4 after measuring where the time goes: 98% of a
  worker's time is waiting for the archive, 2% is calculation. Before: 2,775 stars in 59 minutes, 12 MB/s.
  After: 18 MB/s and 1.7 times as many stars per minute. The run resumes, so nothing was lost but the stars
  in flight.
- **13 Nov.** The search step now runs on 8 processor cores. Checked on 121 stars: identical table, 29 s
  against 140 s on one core.
- **13 Nov, early look** at the first 431 searchable stars of this batch: none passes every check; two score
  above the threshold (one not level, one with too few flares); highest chance-only score 4.35, so the
  threshold had not moved from 6.29.
- **Yield so far** (first 2,785 stars, the most-flaring of the batch): 17% with curves, 9% with 12 usable big
  flares, against 68% and 54% in test 02.
- **14 Nov.** The batch was stopped and resumed three times: for 8 workers, for the new download code, and
  for ten minutes to save battery before the summary email. Failed stars were tried again at each restart;
  the summary table keeps one row per star.

## 10. Sources

As in test 02.
