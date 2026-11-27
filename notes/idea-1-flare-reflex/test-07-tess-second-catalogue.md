# Test 07: TESS flare stars from a second catalogue

| | |
|---|---|
| Idea | 1, flare reflex |
| Status | done |
| Dates | 14 November 2026 |
| Data | TESS 2-minute light curves from MAST for the flare stars of the Seli and others 2025 catalogue (TESS sectors 1 to 69) that are not in the Yang and others 2023 catalogue used so far |
| Cost | expected: first batch 1,376 stars, 8.8 GB, about 12 minutes; second batch 5,180 stars, 33 GB, about 45 minutes; search about 10 minutes; no money. Real: 42.6 GB in 57 minutes of download for both batches; search 9 minutes |
| Tool | `flarestack/flarestack.py`, `afterglow.py`, `vet.py`, unchanged from test 02; `extra/new_catalog_numbers.py` for the numbers before the run |
| Result in one line | No new flagged star. A check for false flares then showed that a fifth of the TESS stars searched so far carry flares that are not flares. With those and the hot stars left out, 2,664 stars are searched and 1,843 are testable: 43 score above chance and the same two as before pass every check. |

## 1. Question

The same as [test 02](test-02-tess-3169-stars.md), on stars the first catalogue did not list.

## 2. What each reading predicts

As in test 02.

## 3. Data

- **Catalogue.** Seli and others 2025: 121,895 flares on 15,130 stars, from TESS 2-minute data of sectors 1 to
  69 (*Known*). The catalogue used so far, Yang and others 2023, stops at sector 30.
- **New stars.** 8,234 of the 15,130 are already in our list. 6,896 are new.
- **Temperature of the new stars** (from the catalogue): 3,455 cooler than 4,000 K, 1,100 from 4,000 to
  5,000 K, 1,556 from 5,000 to 6,500 K, 340 hotter, 445 unknown. The 340 hotter than 6,500 K are left out, after
  the lesson of [test 05](test-05-kepler-3420-stars.md).
- **Sectors.** The 6,896 new stars have 24,058 sectors of 2-minute data, 2 per star at the median; 194 stars
  have 13 or more.

| Batch | Stars | Sectors | Download | Expected testable |
|---|---|---|---|---|
| 5 or more flares in the catalogue (`targets_seli_5plus.txt`) | 1,376 | 4,647 | 8.8 GB | about 346 |
| 1 to 4 flares (`targets_seli_1to4.txt`) | 5,180 | 17,368 | 33 GB | about 229 |

## 4. Method

As in test 02, with the same tool and the same settings. The catalogue only chooses the stars. The flares are
found by the tool itself, in every sector the archive has, including sectors after 69.

Results go into `flarestack/out_v2/` next to the stars of tests 02 and 04, so that one search with one
threshold covers all TESS stars.

**Why this source before more full-frame data.** The unused full-frame sectors of the old stars
([test 06](test-06-fresh-sectors.md), section 5.7) would give about 190 more testable stars for 30 GB and need
a change to the tool. This catalogue gives about 575 for 42 GB with no change.

## 5. Results

### 5.1 Numbers before the run

How many of the new stars will be testable was estimated from the 8,234 stars common to both catalogues: how
they fared in our run, by their number of flares in the new catalogue (*Worked out*).

| Flares in the new catalogue | Common stars | Testable in our run | New stars | Expected testable |
|---|---|---|---|---|
| 1 to 2 | 2,756 | 104 (4%) | 4,409 | 166 |
| 3 to 4 | 1,299 | 80 (6%) | 1,107 | 68 |
| 5 to 9 | 1,510 | 191 (13%) | 908 | 115 |
| 10 to 19 | 1,205 | 425 (35%) | 324 | 114 |
| 20 to 49 | 1,019 | 782 (77%) | 141 | 108 |
| 50 or more | 445 | 435 (98%) | 7 | 7 |
| All | 8,234 | 2,017 | 6,896 | about 579 |

About 322 of the expected testable stars are cooler than 4,000 K.

### 5.2 Pilot: 8 stars

Eight stars from the first list, from its top, middle and end. 4.7 seconds, no errors.

| Star | Catalogue: flares, sectors, temperature | Ours: files, days, flares found | Big flares usable (short / long window) |
|---|---|---|---|
| TIC 950715112 | 84, 3, 3,283 K | 5, 111, 203 | 16 / 16 |
| TIC 141476700 | 75, 3, unknown | 3, 74, 96 | 20 / 10 |
| TIC 283816776 | 73, 3, 3,290 K | 3, 80, 79 | 20 / 16 |
| TIC 67348666 | 71, 3, 3,346 K | 3, 66, 89 | 27 / 19 |
| TIC 69850453 | 12, 2, 2,791 K | 2, 45, 50 | 15 / 10 |
| TIC 82452828 | 12, 2, 3,639 K | 2, 38, 17 | too few flares |
| TIC 54185108 | 6, 3, 3,651 K | 3, 67, 6 | too few flares |
| TIC 54747851 | 6, 1, 5,365 K | 1, 25, 16 | too few flares |

The tool finds more flares than the catalogue lists, because it keeps smaller ones and reads later sectors too.

### 5.3 Temperatures of the TESS stars searched so far

Done while the first batch ran (`extra/tess_temperatures.py`). Both catalogues carry a temperature for most of
their stars; together 19,818 stars have one, and 1,160 of them are hotter than 6,500 K
(`flarestack/out_v2/hot_stars.txt`).

Of the 2,972 stars in the search of [test 04](test-04-tess-10341-stars.md):

| Cooler than 4,000 K | 4,000 to 5,000 K | 5,000 to 6,500 K | Hotter than 6,500 K | Unknown | Radius above 2 Suns |
|---|---|---|---|---|---|
| 1,938 | 418 | 492 | 100 | 24 | 117 |

- Two of the 41 stars above the threshold are hot (TIC 433357868, 6,748 K, and TIC 401283890, 8,869 K). Both
  had already failed a check.
- The two flagged stars are small red dwarfs: TIC 176980970 at 3,201 K and 0.42 solar radii, TIC 270491761 at
  3,365 K and 0.43.
- **The threshold of that search was set by a hot star.** The highest chance score, 5.79, belongs to TIC
  374912345 at 6,871 K. The next is 5.52 from a red dwarf. Without the hot stars the threshold would have been
  6.02 instead of 6.29.

So the search of all TESS stars at the end of this test leaves the hot stars out, as the Kepler search does.

### 5.4 First batch: 1,376 stars with 5 or more listed flares

08:42 to 08:53: 642 seconds, 9.0 GB streamed and deleted.

| | |
|---|---|
| Stars done | 1,376 |
| With curves (20 or more flares found) | 334 |
| Too few flares | 1,041 |
| Failed | 1 (no light curves found) |
| Flares found | 32,163 |
| Testable (12 or more usable big flares) | 178 |

**The estimate was twice too high**: about 346 testable stars were expected. It was taken from the stars that
both catalogues list, and those are the more active ones. Stars that only the second catalogue lists flare
less. The second batch should therefore give about 115 testable stars, not 229.

Quick look at the 330 new stars that can be searched (`extra/quick_scores.py`, 18 seconds, against the
threshold of the earlier search, 6.29): three score above it and each fails a check (TIC 458358301 at 8.40, not
level; TIC 21286574 at 6.61, tied to rotation; TIC 323292649 at 6.44, not the same after smaller and bigger
flares). None passes the shape checks with a score from 5 up to the threshold. The highest chance score among
the new stars is 5.66. So no new flagged star so far.

### 5.5 Second batch: 5,180 stars with 1 to 4 listed flares

08:53 to 09:40: 2,777 seconds, 33.6 GB streamed and deleted.

| | Second batch | Both batches |
|---|---|---|
| Stars done | 5,180 | 6,556 |
| With curves (20 or more flares found) | 175 | 509 |
| Too few flares | 4,998 | 6,039 |
| Failed | 7 (5 with no light curves, 2 file-not-found errors from the archive) | 8 |
| Flares found | 51,248 | 83,411 |
| Testable (12 or more usable big flares) | 93 | 271 |
| Streamed | 33.6 GB | 42.6 GB |

The second batch gave 93 testable stars where the halved estimate said about 115.

All TESS stars from both catalogues now: 20,066 done, 3,496 with curves, 29 failed, 498,782 flares found,
206.3 GB streamed in all. Typical extra brightness after a big flare: +0.15% at half an hour to 2 hours after
the peak, +0.07% at 2 to 4 hours, +0.04% at 3 to 8 hours, +0.01% at 8 to 12 hours.

### 5.6 Do we find the flares the catalogue lists?

Checked at 09:08 on the first batch (1,375 stars), per sector of data:

- We find 1.4 times as many flares as the catalogue lists at the median (1.0 at the low end, 2.3 at the high
  end of the middle 80%). No star gives fewer than a third of the listed flares. The tool keeps smaller flares
  than the catalogue does.
- 29 stars give more than 5 times as many. The extreme is TIC 159346490: 7 listed, 912 found. These are stars
  of 4,200 to 6,100 K that turn in 0.3 to 1.1 days. That is the fault seen in the Kepler pilot
  ([test 05](test-05-kepler-3420-stars.md), section 5.1): the flare finder takes the crests of a fast, regular
  swing for flares.

How far that reaches, over all 3,410 TESS stars with curves so far:

| Flares found per day | Stars | Of them turning in under a day |
|---|---|---|
| median 0.36; 99% of stars below 4.0 | | |
| more than 3 | 76 | 61 |
| more than 4 | 34 | 26 |
| more than 5 | 16 | 12 |

- None of the stars above the old threshold finds more than 4 flares a day.
- The highest chance scores, which set the threshold, come from stars with 0.0 to 0.5 flares a day.
- The flagged stars find 0.09, 0.17 and 0.22 flares a day.

So about 1% to 2% of the stars carry false flares, and they touch neither the threshold nor the flagged stars.

### 5.7 One search over all TESS stars, hot stars left out

09:40 to 09:49, printout in `flarestack/search_tess_two_catalogues.txt`.

| | This search | Search of [test 04](test-04-tess-10341-stars.md) |
|---|---|---|
| Stars with curves | 3,496 | 2,987 |
| Left out as hotter than 6,500 K | 104 | 0 |
| Stars searched | 3,369 | 2,972 |
| Of them from the second catalogue | 497 | 0 |
| Testable (12 usable big flares, short window) | 2,341 | 2,157 |
| Highest score from chance alone | 5.66 | 5.79 |
| Threshold | 6.16 | 6.29 |
| Stars above the threshold | 49 | 41 |
| Pass every check | 2: TIC 176980970 and TIC 270491761 | the same 2 |

- Of the 49: 18 not the same after smaller and bigger flares, 12 not level, 12 too few flares, 5 not
  repeatable, 1 tied to rotation, 2 passed every check.
- Four of the 49 are stars of the second catalogue, and each fails a check: TIC 458358301 (8.40, not level),
  TIC 149603524 (7.77, not level), TIC 21286574 (6.61, tied to rotation), TIC 323292649 (6.44, not the same
  after smaller and bigger flares).
- The two flagged stars keep exactly their scores, 7.92 and 6.59. TIC 159510452 stays below the threshold at
  5.80.
- The threshold is now set by a star of the second catalogue, TIC 440779601 (4,064 K).
- Of the stars searched, 2,151 are cooler than 4,000 K, 535 lie between 4,000 and 5,000 K, 597 between 5,000
  and 6,500 K, and 86 have no catalogue temperature.

Fake steps found again:

| Step lasts | ≤0.05% | ≤0.1% | ≤0.2% | ≤0.5% | Never | Stars with 12 usable flares |
|---|---|---|---|---|---|---|
| 2 h | 25 | 82 | 175 | 388 | 1,748 | 2,341 |
| 2.5 h | 83 | 341 | 793 | 1,472 | 438 | 2,341 |
| 3 h | 158 | 520 | 1,078 | 1,817 | 160 | 2,341 |
| 4 h | 41 | 194 | 641 | 1,305 | 146 | 1,794 |
| 6 h | 79 | 313 | 805 | 1,383 | 162 | 1,794 |
| 8 h | 92 | 353 | 894 | 1,412 | 196 | 1,794 |
| 10 h | 109 | 357 | 893 | 1,382 | 226 | 1,794 |

### 5.8 False flares: the upside-down check

Section 5.6 found stars whose "flares" are crests of a regular swing. The test from the Kepler pilot sorts
them out: run the flare finder on the light curve turned upside down and count the dips
(`extra/dips_check.py`). A real flare star gives many flares and almost no dips.

First round, 10:23: the 503 stars finding more than 1 flare a day and 60 others picked at random.

| Flares found per day | Stars | With 0.3 or more dips per flare |
|---|---|---|
| 1.0 to 1.5 | 220 | 84 |
| 1.5 to 2 | 104 | 61 |
| 2 to 3 | 86 | 69 |
| 3 to 4 | 48 | 43 |
| more than 4 | 41 | 37 |
| 1 or fewer (60 picked at random) | 60 | 15 |

- The picked stars split into two clear groups: 41 give fewer than 0.1 dips per flare, 15 give 0.3 or more, and
  only 4 lie between.
- The 15 are mostly stars of 4,000 to 6,500 K with periods under 1.5 days: close pairs that eclipse each
  other, and fast swingers. The extreme, TIC 219107776, gives 3,659 dips for 111 "flares". Of the 38 picked
  stars cooler than 4,000 K, 3 fail.
- So the flaw is wider than section 5.6 suggested, and it sits mostly in the warmer stars, not in the small
  red stars the idea is about.

Second round, 10:28: every star scoring 5.5 or more and the 60 highest chance scores (121 more stars).

- **The star that set the threshold fails**: TIC 440779601, 219 dips for 196 "flares". The next highest
  chance score, 5.52, comes from a clean red dwarf (TIC 441803471, 1 dip for 55 flares). Without the failing
  stars the threshold is 6.02 instead of 6.16.
- Of the 53 stars scoring 6.02 or more, 10 fail. Every one of them had already failed another check. The
  top scorer of all, TIC 375599392 at 17.49, is one of them (58 dips for 52 "flares").
- **The two flagged stars are clean**: TIC 176980970 gives 1 dip for 79 flares, TIC 270491761 none for 62.
  TIC 159510452 gives 1 for 56.
- No star between 6.02 and 6.16 passes the shape checks, so the lower threshold adds no flagged star.

Rule adopted: a star is left out of the search when it gives 0.3 or more dips per flare.

Stage 1 now counts the dips itself and stores them (`n_dips`), at no extra download. Tested on 4 stars against
their stored results: identical curves and numbers, and the same dip counts as the separate check.

Third round, 10:30 to 11:30: the remaining 2,809 stars with curves, so that the sample is defined the same
way throughout. No failures. All 3,496 stars with curves are now checked (`flarestack/out_v2/dips.csv`).

Dips per flare among the 3,369 stars of the search in 5.7:

| Below 0.1 | 0.1 to 0.2 | 0.2 to 0.3 | 0.3 to 0.5 | 0.5 to 1 | 1 or more |
|---|---|---|---|---|---|
| 2,139 (63%) | 374 | 151 | 139 | 257 | 309 |

| Temperature | Stars searched | With 0.3 or more dips per flare |
|---|---|---|
| Cooler than 4,000 K | 2,151 | 198 (9%) |
| 4,000 to 5,000 K | 535 | 200 (37%) |
| 5,000 to 6,500 K | 597 | 282 (47%) |
| Unknown | 86 | 25 (29%) |

- 705 of the 3,369 stars searched fail the rule (21%), and 498 of the 2,341 counted as testable.
- The flaw sits in the warmer stars: two in five of them fail, against one in eleven of the red dwarfs.
- The split is less sharp than in the 60 picked stars, so the outcome was worked out for three cuts. At 0.2,
  0.3 and 0.5 dips per flare the highest chance score among the stars that remain is the same, 5.52, and the
  threshold is 6.02 in all three cases.

The stars left out are listed in `flarestack/out_v2/dips_stars.txt` (792 stars with curves, hot ones
included) and, together with the hot stars, in `out_v2/left_out.txt`.

### 5.9 The search without the failing stars

11:30 to 11:37, repeated 11:44 to 11:51 after the fix of section 9 (bin width); printout in
`flarestack/search_tess_clean.txt`. Left out: stars hotter than 6,500 K and stars with 0.3 or more dips per
flare. The numbers below are those of the repeated search.

| | This search | Search of 5.7 |
|---|---|---|
| Stars searched | 2,664 | 3,369 |
| Of them from the second catalogue | 317 | 497 |
| Cooler than 4,000 K | 1,953 (73%) | 2,151 (64%) |
| Testable (12 usable big flares, short window) | 1,843 | 2,341 |
| Highest score from chance alone | 5.52 | 5.66 |
| Threshold | 6.02 | 6.16 |
| Stars above the threshold | 43 | 49 |
| Pass every check | 2: TIC 176980970 and TIC 270491761 | the same 2 |

- Of the 43: 17 not the same after smaller and bigger flares, 14 too few flares, 7 not level, 4 not
  repeatable, 2 passed every check.
- The two flagged stars keep their scores, 7.92 and 6.59. TIC 159510452 stays below the threshold, at 5.80
  against 6.02.
- Two of the 43 are stars of the second catalogue and both are not level (TIC 458358301, TIC 149603524).

Fake steps found again:

| Step lasts | ≤0.05% | ≤0.1% | ≤0.2% | ≤0.5% | Never | Stars with 12 usable flares |
|---|---|---|---|---|---|---|
| 2 h | 14 | 47 | 111 | 270 | 1,424 | 1,843 |
| 2.5 h | 63 | 275 | 639 | 1,201 | 299 | 1,843 |
| 3 h | 136 | 429 | 879 | 1,499 | 71 | 1,843 |
| 4 h | 36 | 173 | 548 | 1,113 | 61 | 1,447 |
| 6 h | 74 | 278 | 701 | 1,184 | 72 | 1,447 |
| 8 h | 85 | 316 | 783 | 1,210 | 97 | 1,447 |
| 10 h | 99 | 316 | 773 | 1,192 | 119 | 1,447 |

## 6. What it rules out, and what it cannot

- A step of 0.2% lasting 3 hours would have been found in 48% of the 1,843 testable stars, one of 0.5% in 81%,
  one of 0.1% in 23%. For 6 hours: 48%, 82% and 19% of 1,447 stars.
- The sample is smaller than every number quoted before today, and cleaner: three in four of its stars are
  red dwarfs.
- The earlier counts of testable TESS stars (1,723 in test 02, 2,157 in test 04) included stars with false
  flares. About a fifth should be taken off them.
- As before: steps shorter than about 2 hours are out of reach, and everything tested is a known flare star.

## 7. Open points

- Another catalogue, Lin and others 2024, lists 18,032 flare stars from sectors 1 to 72. Its star table was
  found at VizieR on 14 November: [test 09](test-09-tess-third-catalogue.md).
- 117 of the stars searched so far are larger than 2 Suns: giants and subgiants, not small red stars. They
  are still in.
- The Kepler stars have not had the upside-down check. Their flares come from a published list, so the check
  would have to be made differently there.

## 8. How to reproduce

    cd flarestack
    mkdir -p data_catalogs/seli_2025     # put Table2_flaring_star_catalog.csv from the Zenodo record there
    .venv/bin/python -I extra/new_catalog_numbers.py . data_catalogs/seli_2025 --sectors
    caffeinate -i .venv/bin/python flarestack.py batch --mission tess --list targets_seli_5plus.txt --out out_v2
    caffeinate -i .venv/bin/python flarestack.py batch --mission tess --list targets_seli_1to4.txt --out out_v2
    .venv/bin/python flarestack.py report --out out_v2
    .venv/bin/python -I extra/tess_temperatures.py . data_catalogs      # writes out_v2/hot_stars.txt
    .venv/bin/python afterglow.py out_v2 --skip out_v2/hot_stars.txt

## 9. Corrections and changes

- **14 Nov, 11:44.** A flaw in how the two stages hand over the bin width. For a while stage 1 stored it rounded
  to six decimals (0.166667 hours instead of one sixth). With the rounded value a bin that sits exactly on a
  boundary can fall on the other side of it. 984 TESS stars carried the rounded value. Found because TIC
  176980970, rerun with identical data, scored 7.87 instead of 7.92. Fixed in `afterglow.py` (ten-minute bins
  are exactly ten minutes) and in `flarestack.py` (the width is stored unrounded). The search was repeated:
  567 scores in 356 stars moved, by 0.05 at the median, 16 of them by more than 0.5, the largest by 1.23
  (TIC 158272786, from −0.12 to 1.11). No star crossed the threshold; the 43 stars above it and the two
  flagged stars are the same.
- **14 Nov, 11:52.** Repeat test after the search (`extra/recheck.py`): 14 stars computed again on one
  processor core give exactly the stored numbers, all 49 per star. The search had run on 8 cores at full load.
- **14 Nov, 11:37.** The search of 5.7 counted 2,341 testable stars. 498 of them fail the check for false
  flares (5.8). The count that stands is 1,843 (5.9). The flagged stars and the conclusion are unchanged.
- **14 Nov, 08:54.** The number of testable stars expected from the first batch (346) was twice the number
  found (178). The reason is in 5.4. The expectation for the second batch was halved.

## 10. Sources

- [Seli and others 2025](https://arxiv.org/abs/2412.12989): "Stellar flare morphology with TESS across the main
  sequence", the flare catalogue of sectors 1 to 69. Tables at [Zenodo](https://zenodo.org/records/14179313).
- [Lin and others 2024](https://arxiv.org/abs/2409.02540): a catalogue of 18,032 flare stars from sectors 1 to
  72; models at [Zenodo](https://doi.org/10.5281/zenodo.13149385).
- [MAST](https://mast.stsci.edu/): the TESS light curves.
