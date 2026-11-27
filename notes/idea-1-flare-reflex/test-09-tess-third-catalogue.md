# Test 09: TESS flare stars from a third catalogue, and one search over everything

| | |
|---|---|
| Idea | 1, flare reflex |
| Status | done, open (one new star passes the automatic checks and leans natural) |
| Dates | 14 November 2026 |
| Data | TESS light curves from MAST for the flare stars of the Lin and others 2024 catalogue (sectors 1 to 72) that are in neither of the two catalogues run before and have 10 or more flares in that list |
| Cost | expected: 776 stars, 4.3 GB, about 6 minutes of download; search over all TESS stars about 9 minutes; no money. Real: 5.0 GB in 7 minutes; search 8 minutes |
| Tool | `flarestack/flarestack.py batch --ffi`, `afterglow.py`; `extra/third_catalog_numbers.py` for the numbers before the run |
| Result in one line | The third catalogue added 42 searchable stars and no flagged one. The search over all TESS stars with all their data (2,678 stars, 1,999 testable) leaves two that pass every check: TIC 176980970 as before, and TIC 420113351, which is new and whose extra light fades steadily and grows with flare size. TIC 270491761 no longer passes. |

## 1. Question

The same as [test 02](test-02-tess-3169-stars.md), on the stars that only this catalogue lists. With it, every
public TESS flare catalogue we know of is used.

## 2. What each reading predicts

As in test 02.

## 3. Data

- **Catalogue.** Lin and others 2024: 18,032 flare stars and 249,562 flares, found by machine learning in
  1.3 million TESS 2-minute light curves of sectors 1 to 72 (*Known*). The star table is at VizieR
  (J/AJ/168/234, table 10).
- **New stars.** 13,110 of the 18,032 we had run already or left out on purpose. 4,922 are new; 259 of them
  are hotter than 6,500 K and stay out. Of the 4,663 kept, 2,157 are cooler than 4,000 K, 404 lie between
  4,000 and 5,000 K, 1,804 between 5,000 and 6,500 K, and 298 have no temperature.
- **What is run.** The 776 new stars with 10 or more flares in the list: 2,268 sectors, 4.3 GB. Of them 244 are
  cooler than 4,000 K and 392 lie between 5,000 and 6,500 K.
- **What is not run.** The 3,887 new stars with fewer than 10 listed flares: about 24 GB for about 2 testable
  stars.

## 4. Method

As in test 02, with the additions of [test 08](test-08-tess-with-full-frame-sectors.md): unused 200-second
full-frame sectors are added, and stage 1 counts the dips of every star. Results go into `flarestack/out_v3/`.

## 5. Results

### 5.1 Numbers before the run

Estimated from stars we ran before that only the second catalogue had listed. That is the fair comparison:
the estimate of [test 07](test-07-tess-second-catalogue.md) used stars that both catalogues listed and came
out twice too high. "Testable" here means 12 usable big flares and passing the false-flare check.

| Flares in the third catalogue | Comparable stars run before | Testable | New stars | Expected testable |
|---|---|---|---|---|
| 1 to 2 | 879 | 0 | 1,853 | 0 |
| 3 to 4 | 1,187 | 0 | 1,318 | 0 |
| 5 to 9 | 1,377 | 3 (0.2%) | 716 | 2 |
| 10 to 19 | 709 | 26 (4%) | 245 | 9 |
| 20 to 49 | 294 | 83 (28%) | 493 | 139 |
| 50 or more | 42 | 30 (71%) | 38 | 27 |
| All | 4,488 | 142 | 4,663 | about 177 |

### 5.2 The batch

12:20 to 12:27: 776 stars in 398 seconds, 5.0 GB streamed and deleted.

| | |
|---|---|
| With curves (20 or more flares found) | 72 |
| 12 or more usable big flares | 50 |
| Of the 72, failing the false-flare rule | 30 |
| Failed | 8 (5 with no light curves, 3 file-not-found errors from the archive) |

**The estimate was too high again**, by a factor of 3.5 this time: about 177 testable stars were expected and
at most 50 came. Nine in ten of these stars give fewer than 20 flares with our finder, though the catalogue
lists 10 or more for each. The stars that only this catalogue has owe their place to flares its
machine-learning method finds and ours does not. The run was cheap, so nothing was lost but the forecast.

### 5.3 One search over all TESS stars with all their data

12:28 to 12:36, printout in `flarestack/search_tess_all_data.txt`. Three catalogues, 2-minute data plus the
unused 200-second full-frame sectors ([test 08](test-08-tess-with-full-frame-sectors.md)); hot stars and stars
with false flares left out, the false-flare rule applied with all data counted.

| | This search | Search of [test 07](test-07-tess-second-catalogue.md), 2-minute data, two catalogues |
|---|---|---|
| Stars run in all | 20,842 | 20,066 |
| With curves | 3,564 | 3,496 |
| Left out: hot or false flares | 884 | 809 |
| Stars searched | 2,678 | 2,664 |
| Cooler than 4,000 K | 1,963 (73%) | 1,953 |
| With full-frame sectors | 826 | 0 |
| From the third catalogue | 42 | 0 |
| Testable (12 usable big flares, short window) | 1,999 | 1,843 |
| Highest score from chance alone | 6.17 | 5.52 |
| Threshold | 6.67 | 6.02 |
| Stars above the threshold | 33 | 43 |
| Pass every check | 2: TIC 176980970, TIC 420113351 | 2: TIC 176980970, TIC 270491761 |

- Of the 33: 13 not the same after smaller and bigger flares, 10 too few flares, 5 not level, 3 not
  repeatable, 2 passed every check.
- The threshold rose because one star, TIC 161172848, scored 6.17 on flare-free moments once its full-frame
  sector was added (the next highest is 5.57). The outcome does not hinge on it: no star between 6.02 and 6.67
  passes the shape checks either.
- **TIC 176980970** is unchanged at 7.92. It has no full-frame data of the kind the tool reads.
- **TIC 270491761** scores 7.18 in the long window and fails the repeatability check; in the short window it is
  at 5.53. It no longer passes ([test 06](test-06-fresh-sectors.md), section 5.8).
- **TIC 159510452** is at 4.09.
- **TIC 420113351** is new: 8.19 in the long window, where it had 5.13 on 2-minute data alone. See 5.4.
- No star of the third catalogue scores above the threshold.

Fake steps found again:

| Step lasts | ≤0.05% | ≤0.1% | ≤0.2% | ≤0.5% | Never | Stars with 12 usable flares |
|---|---|---|---|---|---|---|
| 2 h | 14 | 44 | 112 | 275 | 1,576 | 1,999 |
| 2.5 h | 64 | 262 | 648 | 1,236 | 383 | 1,999 |
| 3 h | 136 | 437 | 945 | 1,582 | 88 | 1,999 |
| 4 h | 39 | 185 | 587 | 1,223 | 69 | 1,622 |
| 6 h | 73 | 287 | 764 | 1,308 | 83 | 1,622 |
| 8 h | 88 | 341 | 839 | 1,342 | 105 | 1,622 |
| 10 h | 94 | 338 | 827 | 1,332 | 130 | 1,622 |

Repeat test after the search: 14 stars computed again on one processor core give exactly the stored numbers.

### 5.4 The new star: TIC 420113351

A red dwarf of 3,868 K and 0.63 solar radii, turning in 41.9 hours, in all three catalogues. Very active: 284
flares in 901 days of data (31 sectors of 2-minute data and 10 full-frame sectors), 13 dips.

| | With all data | 2-minute data alone |
|---|---|---|
| Score, long window | 8.19 | 5.13 |
| Best step | 0.25% until 5.5 hours | 0.11% until 8 hours |
| Flares used | 18 of the biggest 28 | 24 |
| Smaller half, bigger half | 6.02 and 2.54: same every time | 0.18 and 6.00: not the same |
| Earlier half, later half | 4.19 and 2.23: repeatable | 0.45 and 10.67: not repeatable |

Second look (`vet.py`, which now reads the full-frame sectors too), ppm:

| Flares | Number | Energy | Hours 1 to 2 | 2 to 3 | 3 to 4 | 4 to 5 | 5 to 6 | 6 to 7 | 7 to 8 | 8 to 9 |
|---|---|---|---|---|---|---|---|---|---|---|
| The biggest (the search used these) | 15 | 187 s | +6,670 | +6,131 | +3,860 | +2,875 | +986 | +169 | −602 | −920 |
| Middle | 58 | 29 s | +2,082 | +1,120 | +467 | +375 | +165 | +166 | +152 | +55 |
| Smallest | 62 | 10 s | +1,539 | +1,074 | +770 | +565 | +696 | +561 | +77 | +196 |

- **The extra light is not level.** After the biggest flares it slides from +0.67% to nothing over five hours
  and goes on below zero. The automatic check for "level" lets it through because that check compares only
  the two halves of the step.
- **It follows flares of every size and grows with them.** The 120 smaller flares show +524 ± 197 ppm in the
  flagged hours, the biggest +4,279 ± 556. In five groups by energy: +385, +516, +478, +599, +2,727 ppm. That
  is the first item on the idea's own list of what would kill it.
- A step of the flagged size would have shown in the smaller flares as +2,136 ppm; they fall 8.2 sigma short.
- "Grows with flare size" and "switched on above one size" fit about equally (chi-square 98.0 and 94.7).

Reading: a strong ordinary afterglow of very big flares, which the fade model of the search follows badly. It
passes the automatic checks and it leans natural, like KIC 6290811 in the Kepler run. Picture:
`flarestack/out_v3/tess_420113351_vet.png`.

### 5.5 A stricter shape check, tried and not adopted

13:10. The automatic "level" check let TIC 420113351 through. A stricter, model-free check was tried
(`extra/slide_check.py`): take the averaged curve as it is and measure how far the light declines across the
second half of the step, as a share of the step's height.

| | Decline as a share of the step | How sure |
|---|---|---|
| TIC 176980970 | 0.22 | 0.3 sigma: level |
| TIC 420113351 | 0.86 | 2.7 sigma: sliding |
| TIC 270491761 (long window) | 1.17 | 1.5 sigma |

As a rule ("more than half the step, at 2 sigma") it marks TIC 420113351 and 15 more of the 33 stars above the
threshold, all of which had failed another check already, and it passes TIC 176980970.

**But it cannot be a rule.** Put to fake level steps at the smallest size the search finds, it turns away 45%
of 3-hour steps (239 stars) and 59% of 6-hour steps (193 stars). Under a small real step the star's own
afterglow is still fading, and the plain curve cannot tell the two apart; only the fade model can. Adopting
the rule would have halved what the search can find. It is kept as a number to read at the second look, for
steps that are large next to the afterglow. The search's checks are unchanged.

## 6. What it rules out, and what it cannot

- A step of 0.2% lasting 3 hours would have been found in 47% of the 1,999 testable stars, one of 0.5% in 79%,
  one of 0.1% in 22%. For 6 hours: 47%, 81% and 18% of 1,622 stars.
- **Scores from a dozen flares are not stable.** When full-frame sectors were added, about one star in six
  changed its long-window score by more than 2, up or down (test 08, section 5.2). TIC 270491761 lost its place that way and TIC
  420113351 gained one. A star that passes the checks with 12 to 18 flares is a star to watch, nothing more.
- As before: steps shorter than about 2 hours are out of reach, and everything tested is a known flare star.

## 7. Open points

- The check for "level" is lenient: it let TIC 420113351 through. A stricter one was tried and would cost
  half the sensitivity (5.5). The second look stays necessary for every star that passes.
- The threshold rests on the single highest chance score. One star moved it from 6.02 to 6.67.
- The 3,887 stars of the third catalogue with fewer than 10 listed flares were not run.

## 8. How to reproduce

    cd flarestack
    .venv/bin/python -I extra/third_catalog_numbers.py . data_catalogs/lin_2024 --sectors
    caffeinate -i .venv/bin/python flarestack.py batch --mission tess --ffi --list targets_lin_10plus.txt --out out_v3
    .venv/bin/python flarestack.py report --out out_v3
    .venv/bin/python afterglow.py out_v3 --skip out_v3/left_out.txt

## 9. Corrections and changes

- **14 Nov, 12:27.** Expected testable stars 177, found at most 50 (5.2). After the false-flare rule 42 of the
  new stars are in the search.

## 10. Sources

- [Lin and others 2024](https://arxiv.org/abs/2409.02540): the catalogue; tables at
  [VizieR, J/AJ/168/234](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/AJ/168/234).
- [MAST](https://mast.stsci.edu/): the TESS light curves.
