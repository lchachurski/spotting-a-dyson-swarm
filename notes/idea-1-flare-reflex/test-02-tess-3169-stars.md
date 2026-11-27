# Test 02: 3,169 TESS stars

| | |
|---|---|
| Idea | 1, flare reflex |
| Status | done |
| Dates | 13 November 2026 |
| Data | TESS 2-minute light curves from MAST for 3,169 stars of the Yang and others 2023 flare catalogue |
| Cost | 65.5 GB streamed and deleted; 117 minutes of download and curves; 25 minutes of search; 237 MB of results kept; no money |
| Tool | `flarestack/flarestack.py` version 2, `flarestack/afterglow.py` |
| Result in one line | Afterglows after big flares almost everywhere. 36 stars score above chance; 2 pass every check, 1 sits at the chance level. No confirmed step. |

## 1. Question

After a star's big flares, does it sit a fixed amount brighter than normal for a few hours and then drop back,
the same way every time?

## 2. What each reading predicts

| | Swarm with a flare reflex | Ordinary flare star |
|---|---|---|
| Hours after a big flare | a level step, then a sudden drop | a glow that fades steadily |
| Bigger flare | same step | stronger and longer glow |
| Earlier and later years | same step | similar on average, with scatter |
| Star's rotation | no link | glow can follow the patch that flared |

The search is built on the left column. It uses only each star's biggest flares, because a reflex is expected
to ignore flares below some danger level.

## 3. Data

- **Catalogue.** Yang and others 2023: 60,810 flares on 13,510 stars from TESS sectors 1 to 30 (*Known*). It
  is only used to choose stars. The tool finds its own flares, in every sector available today, so it finds
  many more.
- **First batch.** The 518 stars with 20 or more catalogued flares (`targets_min20.txt`).
- **Second batch.** The 2,651 stars with 5 to 19 catalogued flares (`targets_5to19.txt`).
- **Per star.** Every SPOC 2-minute light curve, PDCSAP flux, standard quality mask. Files are streamed from
  the public archive, used and deleted.

| | Stars | With curves | Too few flares | Failed | Flares found | Downloaded | Time |
|---|---|---|---|---|---|---|---|
| First batch | 518 | 507 | 11 | 0 | 117,073 | 21.1 GB | 40 min |
| Second batch | 2,651 | 1,654 | 993 | 4 | 144,167 | 44.4 GB | 77 min |
| Together | 3,169 | 2,161 | 1,004 | 4 | 261,240 | 65.5 GB | 117 min |

"Too few flares" means the tool found fewer than 20 flares, or no flare class had 8 usable flares. The four
failures: TIC 1981303680, 165599287 and 2023948529 have no 2-minute light curves in the archive listing;
TIC 733027940 has a listed file that is missing (HTTP 404).

The share of stars that end up testable falls quickly with the number of catalogued flares:

| Catalogued flares | Stars run | With curves | At least 12 usable big flares |
|---|---|---|---|
| 5 | 566 | 35% | 20% |
| 6 | 433 | 45% | 29% |
| 7 | 317 | 54% | 36% |
| 8–9 | 427 | 70% | 52% |
| 10–14 | 622 | 84% | 68% |
| 15–19 | 286 | 93% | 81% |
| 20–39 | 358 | 97% | 93% |
| 40 and more | 160 | 100% | 100% |

## 4. Method

Stage 1, per star (`flarestack.py`):

1. Find flares: at least 3 points in a row more than 3 sigma above a running median.
2. Find the rotation period. Stars that turn in 2.5 days or less are compared with themselves 1 to 6 turns
   earlier and later, which removes spots without smoothing away a step that lasts hours. The half day after
   each big flare is never used as comparison data.
3. Pick the most selective flare class (biggest 5%, 10%, 25% or 50% by energy) that still has 15 usable flares.
4. Cut out the hours around each big flare that is alone in its window, lined up on the flare's peak, and
   subtract a baseline fitted to the hours before the flare and the hours after the test window. Two window
   sets: short (test 0 to 4 h) and long (test 0 to 12 h).
5. Do the same at 4,000 random moments, and at the same rotation phase a few turns away from each flare. Those
   curves are the star's noise.
6. Add a fake step and measure what share survives the whole recipe.

Stage 2, per star (`afterglow.py`): fit the natural fade (standard flare shape, a slow tail that grows with
flare energy, a slow tail common to all flares), then ask whether adding a level step that ends at some time
after the peak improves the fit. Five checks:

1. **Score** above the threshold. The score is the improvement compared with the same fit on the star's
   no-flare curves. The threshold is half a point above the highest score chance alone reached in the run.
2. **Level.** The extra light is about as strong at the start of the step as at its end (ratio 0.5 to 2).
3. **Not tied to rotation.** The step does not end just after a whole number of turns.
4. **Same every time.** The step shows in the smaller and the bigger half of the big flares, at sizes within
   a factor of 2. Needs 12 flares.
5. **Repeatable.** The same for the earlier and the later half.

Fake steps of known size are added to find the smallest one that passes all five.

## 5. Results

### 5.1 What the stars did

Extra brightness after a big flare, compared with the hours before it, across the 2,161 stars with curves
(ppm; 10,000 ppm = 1%).

| Hours after the peak | Median | Positive in | 75% of stars below | 90% | 95% | 99% |
|---|---|---|---|---|---|---|
| 0.5–2 | +1,730 | 96% | 3,019 | 4,870 | 6,592 | 14,402 |
| 2–4 | +848 | 93% | 1,782 | 3,169 | 4,661 | 13,284 |
| 3–8 | +490 | 83% | 1,114 | 2,332 | 3,563 | 8,630 |
| 8–12 | +118 | 64% | 447 | 934 | 1,500 | 4,420 |

In 85% of 2,149 stars the afterglow at 2 to 4 hours is stronger after bigger flares. 37,384 big flares were
averaged in all. This is how ordinary flare stars behave, and it matches the pilot star.

### 5.2 The search

2,158 stars searched. Chance alone reached 5.79 in 4,131 tries (4 tries above 5, 15 above 4), so the
threshold was 6.29. Scores with real flares: median 0.6, 90% below 3.0, 99% below 6.1, highest 17.5.

36 stars scored above the threshold:

| What became of them | Stars |
|---|---|
| Not the same after smaller and bigger flares | 14 |
| Too few big flares to split in two | 11 |
| Not level | 7 |
| Not repeatable | 2 |
| Passed every check | 2: TIC 176980970 and TIC 270491761 |

A third star, TIC 159510452, passes checks 2 to 5 with a score of 5.80, level with the best chance score.
No other star passes checks 2 to 5 with a score above 5. The three are followed up in
[test 03](test-03-three-flagged-stars.md).

The eight highest scores, for the record: TIC 375599392 (17.5, not level, a step of 8% is no step),
388081074 (14.4, not the same every time), 157835109 (12.9, 9 flares), 422692632 (11.6, not the same),
404012623 (10.7, 10 flares), 277798746 (10.6, not the same), 450060052 (9.7, 10 flares), 250602194 (9.5,
10 flares). Full table: `flarestack/out_v2/stage2.csv`; printed summary: `flarestack/search_3169_stars.txt`.

### 5.3 Fake steps found again

Number of stars in which a fake step of the given size, lasting the given time after the flare peak, passes
all five checks.

| Step lasts | ≤0.05% | ≤0.1% | ≤0.2% | ≤0.5% | ≤1% | Never | Stars with 12 usable flares |
|---|---|---|---|---|---|---|---|
| 1.5 h | 0 | 0 | 0 | 0 | 0 | 1,722 | 1,722 |
| 2.0 h | 11 | 45 | 97 | 225 | 313 | 1,363 | 1,722 |
| 2.5 h | 58 | 246 | 583 | 1,094 | 1,325 | 323 | 1,722 |
| 3.0 h | 119 | 394 | 832 | 1,387 | 1,587 | 81 | 1,722 |
| 4.0 h | 30 | 159 | 525 | 1,054 | 1,263 | 72 | 1,401 |
| 6.0 h | 61 | 256 | 665 | 1,131 | 1,272 | 81 | 1,401 |
| 8.0 h | 71 | 296 | 742 | 1,160 | 1,260 | 106 | 1,401 |
| 10.0 h | 79 | 301 | 734 | 1,136 | 1,232 | 131 | 1,401 |

1,723 stars have 12 usable big flares in the short window set; the one flagged there is left out of its row.

## 6. What it rules out, and what it cannot

- A step of 0.2% lasting 3 hours would have been found in 48% of the testable stars, and one of 0.5% in 81%.
  Steps lasting 6 hours do about as well (47% and 81%).
- Steps of 2 hours are found in about one star in five, however big. Steps of 1.5 hours are never found: the
  flare itself is still bright then.
- Steps longer than about 11 hours fall outside the window.
- Stars with fewer than 12 usable big flares can score high but cannot be judged.
- The checks can pass an ordinary afterglow when few flares are averaged or when a star's big flares are all
  about the same size. That is what test 03 is for.
- The rotation check looks at whole turns only. A step that ends at half a turn is not caught.
- TESS pixels are 21 arcsec wide. A neighbour's flares can land on the target.
- 3,169 stars are a tiny sample of the sky, and all of them are known flare stars.

## 7. Open points

- The three stars of test 03.
- The threshold is set by the single highest chance-only score, which moves with the random numbers (4.75 in
  one run, 5.79 in another). A steadier rule would use more chance-only fits per star. Search step only,
  about 25 minutes more.
- A check for steps that end at half a turn of the star. Search step only.
- Stage 1 keeps only the curves of the big flares. Keeping every flare would let the search test "switched on
  above one size, or growing with size" for every star. That means fetching everything again: 65 GB, about
  2 hours.

## 8. How to reproduce

    cd flarestack
    .venv/bin/python flarestack.py targets --min-flares 20 --out targets_min20.txt
    .venv/bin/python flarestack.py targets --min-flares 5 --max-flares 19 --out targets_5to19.txt
    caffeinate -i .venv/bin/python flarestack.py batch --mission tess --list targets_min20.txt --out out_v2
    caffeinate -i .venv/bin/python flarestack.py batch --mission tess --list targets_5to19.txt --out out_v2
    .venv/bin/python flarestack.py report --out out_v2
    .venv/bin/python afterglow.py out_v2

`batch` can be stopped and started again; it skips stars already done. Only `summary.csv`, `stage2.csv` and the
files of the three flagged stars are kept in the repository; the other 3,000 result files can be rebuilt with
the commands above.

## 9. Corrections and changes

- **14 Nov, 11:37.** The 1,723 testable stars of this note include stars hotter than 6,500 K and stars whose
  "flares" are eclipses or crests of a regular swing, about a fifth in all. The cleaned search is in
  [test 07](test-07-tess-second-catalogue.md), sections 5.8 and 5.9. The flagged stars are unchanged.

- **13 Nov.** The first pass over the 518 stars used a simpler method (flares lined up on their end, no fade
  model). It was replaced the same day by the version described here; the numbers of the first pass are not
  used anywhere.
- **13 Nov.** An estimate from the simulation in chapter 1 (0.03% detectable with ten flares) was far too
  hopeful for real stars, which flicker by themselves. Real limits are in 5.3.
- **13 Nov.** A crash dropped 12 of the 2,651 stars: when a flare class had no usable flare, one line asked
  for the first row of an empty table. Fixed, and the 12 stars were rerun (9 gave curves).
- **13 Nov.** The search used one shared stream of random numbers, so a star's score depended on which other
  stars were in the run. Each star now has its own fixed stream. The search was rerun on all stars. Before:
  threshold 5.25, 79 stars above, 3 passed. After: threshold 6.29, 36 above, 2 passed.
- **13 Nov, consistency.** All result files come from one version of the analysis. Twelve stars rerun from
  scratch (5 from each batch and the two flagged) gave their saved curves and summaries back exactly; the
  search numbers of 28 stars recomputed gave the saved table back exactly.

## 10. Sources

- [Yang and others 2023](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/A+A/669/A15): the flare catalogue the stars
  were chosen from (read through VizieR, catalogue J/A+A/669/A15).
- [MAST](https://mast.stsci.edu/): the public archive of TESS and Kepler light curves.
- [Davenport and others 2014](https://arxiv.org/abs/1411.3723v1): the standard flare shape used in the fade model.
