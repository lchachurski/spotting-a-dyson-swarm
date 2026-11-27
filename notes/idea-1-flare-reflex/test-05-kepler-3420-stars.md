# Test 05: 3,420 Kepler flare stars

| | |
|---|---|
| Idea | 1, flare reflex |
| Status | done, open (one star at the threshold) |
| Dates | 14 November 2026 |
| Data | Kepler 30-minute light curves from MAST for the 3,420 stars of the Yang and Liu 2019 flare catalogue, four unbroken years each |
| Cost | expected: about 24 GB, about 30 minutes of download, about 15 minutes of search. Real: 22.2 GB streamed and deleted, 28 minutes of download with 8 workers while a TESS batch shared the link, about 9 minutes of search; no money |
| Tool | `flarestack/flarestack.py` with `--mission kepler --cadence long`, `flarestack/afterglow.py`, `flarestack/vet.py` |
| Result in one line | No confirmed step. With the 54 hot stars left out, 16 of 2,236 stars score above chance and 2 pass every check: one is an afterglow that grows with the flare, the other (KIC 6219880) sits at the threshold, looks ordinary by eye and stays formally open. |

## 1. Question

The same as [test 02](test-02-tess-3169-stars.md), on a second telescope. Kepler watched each star for four
years with about 80 times more light per star than TESS, so far smaller steps can be found, but it took a
picture only every 30 minutes.

## 2. What each reading predicts

As in test 02.

## 3. Data

- **Catalogue.** Yang and Liu 2019: 162,262 flares on 3,420 stars (*Known*). Median 18 flares per star, mean
  47; 512 stars have 100 or more, 1,652 have 20 or more.
- **Per star.** About 17 files of 0.4 MB, 7 MB in all.
- **Flares.** Taken from the published list, not found by the tool (see section 9).

## 4. Method

As in test 02, with four differences for 30-minute data:

1. **Flares come from the published list.** Their height and energy are measured here against a straight line
   from just before to just after the flare.
2. **Short unlisted flares and glitches are masked**: any point that stands 3.5 sigma from the median of its
   four neighbours, either way, and the point after it.
3. **Bins follow the sampling** (29.4 minutes) instead of 10 minutes.
4. **The rotation is removed for stars that turn in up to 6 days** (2.5 days for TESS), because the unbroken
   months allow it. Every listed flare counts as a big flare, so a class "all" is allowed, and a star needs 8
   listed flares to be stacked.

The slow start, as asked: 3 stars, then 8, then 40 spread over the list, then the 400 most-flaring, then all,
with a look at the results after each step.

## 5. Results

### 5.1 Pilot stars

| Step | What was learnt |
|---|---|
| 3 stars, own flare finder | Found 5 times more "flares" than the catalogue. Run on the light curve turned upside down it found as many "dips" as flares on one star (GJ 1243: 1,889 and 1,867). It was mistaking the regular brightness swing of fast-spinning stars for flares. |
| 4 stars, published flares | All listed flares used. Noise still poor (0.3% to 0.6% for a 3-hour step), with spikes from unlisted short flares. |
| 8 stars, plus masking | A quiet star reaches 0.009% for a 3-hour step and 0.006% for 8 hours. Very active stars stay at 0.3% to 0.6%. |
| 4 stars, three ways of removing the star's own variation | Removing the rotation for periods up to 12 days halved the noise of the short window for two stars with periods near 6 days; a more flexible baseline did not help. |
| 40 stars across the list | 27 with curves. Nothing above the threshold. An 8-hour step of 0.05% found again in 9 of 22 testable stars, of 0.2% in 21. Download and curves: 20 seconds. |
| 400 most-flaring stars | All 400 with curves, 2.8 GB, 206 seconds. Typical extra brightness after a big flare about +0.09% from half an hour to 8 hours, +0.03% at 8 to 12 hours. 8 stars above the threshold of 6.0; 2 passed every check. |

### 5.2 Fake steps found again, 400 most-flaring stars

| Step lasts | ≤0.05% | ≤0.1% | ≤0.2% | ≤0.5% | Never | Stars with 12 usable flares |
|---|---|---|---|---|---|---|
| 3 h | 0 | 8 | 14 | 20 | 292 | 313 |
| 4 h | 9 | 36 | 115 | 172 | 209 | 398 |
| 6 h | 74 | 171 | 297 | 356 | 31 | 398 |
| 8 h | 118 | 261 | 362 | 391 | 0 | 398 |
| 10 h | 141 | 276 | 365 | 392 | 0 | 398 |

Kepler is far better than TESS for steps of 6 hours and more (0.05% in a third of the stars, against 4% of
the TESS stars) and worse for steps of 3 hours, where 30-minute sampling leaves too few points after the flare.

### 5.3 The two stars that passed the automatic checks (first 400)

**KIC 7838383.** Step of 0.24% until 6 hours, 124 events, score 9.0. Rejected. The catalogue gives it a
surface temperature of 7,077 K, far hotter than a flare star. Its light curve is a smooth swing of about 1%
on a time scale of half a day to a day, the mark of a pulsating star, and the listed "flares" sit on the
crests of that swing. After the "step" the brightness goes on down to −0.29% at 12 hours: a swing, not a step.

**KIC 6290811.** A red dwarf (3,546 K) turning in 2.8 days. Step of 0.036% until 7.5 hours after 32 big
flares, score 6.03 against a threshold of 6.0. Second look: its 84 smaller flares show +165 ± 78 ppm where the
big ones show +757 ± 129; in five groups by flare energy the extra light is +157, +148, +200, +433, +684 ppm.
In all three size groups the light fades steadily over about 8 hours. That is an afterglow growing with the
flare. A step of the flagged size would have shown in the smaller flares as +332 ppm; they fall 2.1 sigma
short of it.

### 5.4 All 3,420 stars

| | |
|---|---|
| Stars done | 3,420, none failed |
| With curves | 2,290 |
| Too few listed flares | 1,130 |
| Typical extra brightness after a big flare | +0.04% at half an hour to 2 hours, +0.05% at 2 to 4 hours, +0.04% at 3 to 8 hours, +0.01% at 8 to 12 hours |
| Noise limit for a 3-hour step | best 33 ppm, median 770 ppm |
| Noise limit for an 8-hour step | best 25 ppm, median 611 ppm |

Search: 2,290 stars. Chance alone reached 5.5, threshold 6.0. Scores with real flares: median 0.9, 90% below
2.9, 99% below 5.1, highest 10.0. 19 stars above the threshold: 7 not the same after smaller and bigger
flares, 5 not level, 1 not repeatable, 1 too few flares, 1 tied to rotation, 4 passed every check.

| Star | Catalogue temperature | Step | Flares | Score | Reading |
|---|---|---|---|---|---|
| KIC 7838383 | 7,077 K | 0.24% until 6.0 h | 124 | 9.0 | pulsating star, set aside (5.3) |
| KIC 3626325 | 7,084 K | 0.29% until 5.5 h | 50 | 8.1 | hot star; after the "step" the brightness goes on down to −0.48% at 12 h: a swing like KIC 7838383. Set aside. Its raw light curve was not looked at. |
| KIC 6290811 | 3,546 K | 0.036% until 7.5 h | 32 | 6.0 | afterglow growing with flare size (5.3) |
| KIC 6219880 | 5,842 K, log g 3.45 | 0.017% until 5.0 h | 15 | 6.1 | open. Average +319, +228, +173, +233 ppm in hours 1 to 5, then +4, +21, +49, +23 ppm. Both halves by size (164 and 89 ppm) and by date (111 and 151 ppm) show it. All 15 listed flares were used, so no smaller flares are left for a second look. By eye (01:15, picture `flarestack/out_kepler/kepler_6219880_flares.png`) its 15 flares are ordinary: a sharp rise of 0.1% to 1.7% and a decay within 1 to 4 hours, on a slow drift from the star's rotation. Nothing in the hours after stands out in single flares. The simplest reading is the tail of ordinary flares; formally it stays open. |

Fake steps found again, all stars:

| Step lasts | ≤0.05% | ≤0.1% | ≤0.2% | ≤0.5% | Never | Stars with 12 usable flares |
|---|---|---|---|---|---|---|
| 2.5 h | 16 | 25 | 53 | 64 | 1,674 | 1,740 |
| 3 h | 285 | 559 | 741 | 825 | 894 | 1,740 |
| 4 h | 402 | 841 | 1,283 | 1,511 | 321 | 1,884 |
| 6 h | 661 | 1,231 | 1,639 | 1,812 | 39 | 1,884 |
| 8 h | 811 | 1,388 | 1,731 | 1,857 | 6 | 1,884 |
| 10 h | 851 | 1,400 | 1,744 | 1,855 | 8 | 1,884 |

### 5.5 Hot stars left out

`extra/kepler_temperatures.py` adds the catalogue temperature to the search table. Of the 2,290 stars searched,
54 (2%) are hotter than 6,500 K and 557 are cooler than 4,000 K. Three of the 19 stars above the threshold are
hot: the two set aside as pulsating stars (KIC 7838383 and KIC 3626325) and KIC 9267997, which had already
failed a check.

The search without the 54 hot stars (03:20, printout in `flarestack/search_kepler_without_hot.txt`):

| | All stars (5.4) | Hot stars left out |
|---|---|---|
| Stars searched | 2,290 | 2,236 |
| Testable (12 usable flares) | 1,884 | 1,847 |
| Highest score from chance alone | 5.5 | 5.5 |
| Threshold | 6.0 | 6.0 |
| Stars above the threshold | 19 | 16 |
| Pass every check | 4 | 2: KIC 6290811 (afterglow) and KIC 6219880 (at the threshold) |

Of the 16: 6 not the same after smaller and bigger flares, 5 not level, 1 not repeatable, 1 too few flares,
1 tied to rotation, 2 passed every check.

Fake steps found again, hot stars left out:

| Step lasts | ≤0.05% | ≤0.1% | ≤0.2% | ≤0.5% | Never | Stars with 12 usable flares |
|---|---|---|---|---|---|---|
| 2.5 h | 16 | 25 | 53 | 64 | 1,636 | 1,702 |
| 3 h | 268 | 537 | 718 | 802 | 879 | 1,702 |
| 4 h | 379 | 812 | 1,251 | 1,475 | 321 | 1,847 |
| 6 h | 636 | 1,201 | 1,606 | 1,776 | 39 | 1,847 |
| 8 h | 786 | 1,356 | 1,697 | 1,821 | 6 | 1,847 |
| 10 h | 824 | 1,368 | 1,709 | 1,818 | 8 | 1,847 |

**How these numbers were made.** Nothing was searched again. A star's row depends only on its own data, its
own fixed random numbers and the threshold. The threshold did not move: the highest chance score, 5.47, belongs
to KIC 12646843, which is not hot. So the rows of the first search are exactly the rows a new search would
give, and `afterglow.py --reuse` takes them from the stored table in a second instead of 9 minutes. Checked on
14 stars: a real search without the three hot ones among them, and the reused rows, gave the same printout and
the same table byte for byte. All 14 rows also equalled their rows in the full run.

## 6. What it rules out, and what it cannot

- With the hot stars left out: a step of 0.05% lasting 6 hours would have been found in 34% of the 1,847
  testable stars, one of 0.1% in 65%, one of 0.2% in 87%. For 8 hours: 43%, 73% and 92%. TESS reaches 0.05% at
  6 hours in 4% of its stars.
- Steps of 3 hours are found in under half of the stars at any size, and shorter ones hardly ever: at
  30-minute sampling too few points are left between the flare and the end of the step.
- The stars are of many kinds. Those hotter than 6,500 K are now left out. Everything cooler is still in, from
  red dwarfs to stars like the Sun, though the idea is about small red stars.

## 7. Open points

- KIC 6219880 was looked at by eye (5.4). What kind of star it is, beyond the catalogue numbers (5,842 K,
  log g 3.45), has not been checked. Checked on 23 November against the TESS Input Catalog, which rests on
  Gaia's distance: a star a little bigger and brighter than the Sun (1.25 Sun widths, 5,965 K, 588 parsecs
  away), not the giant that log g 3.45 suggests. See the [README](README.md), "The two open stars beside the
  Sun".
- The temperature cut removes only stars hotter than 6,500 K. 557 of the stars searched are cooler than
  4,000 K; the rest in between are not small red stars either.
- The published list leaves out short flares. They are masked as single high points, but their afterglows, if
  any, stay in the comparison data.
- The rule for removing the rotation up to 6 days rests on four stars.

## 8. How to reproduce

    cd flarestack
    .venv/bin/python flarestack.py targets --mission kepler --min-flares 1 --out targets_kepler.txt
    caffeinate -i .venv/bin/python flarestack.py batch --mission kepler --cadence long --list targets_kepler.txt --out out_kepler --cache data_kepler
    .venv/bin/python flarestack.py report --out out_kepler
    .venv/bin/python afterglow.py out_kepler
    .venv/bin/python extra/kepler_temperatures.py out_kepler      # catalogue temperatures; writes out_kepler/hot_stars.txt
    .venv/bin/python afterglow.py out_kepler --skip out_kepler/hot_stars.txt --reuse    # without the hot stars, from the stored rows (a second)
    .venv/bin/python afterglow.py out_kepler --skip out_kepler/hot_stars.txt            # the same by searching again (9 minutes)
    .venv/bin/python vet.py out_kepler --id 6290811

## 9. Corrections and changes

- **14 Nov.** The tool's own flare finder is not used for Kepler. It was built for TESS's 2-minute data, where
  a flare is many points long. In Kepler's far more precise 30-minute data it flagged the crests of the
  rotation swing.
- **14 Nov.** First version of the Kepler path kept unlisted short flares in the comparison data; they are now
  masked.
- **14 Nov, 03:20.** Stars hotter than 6,500 K are left out of the search (5.5). Section 5.4 keeps the counts of
  the first search with all stars; `out_kepler/stage2.csv` now holds the 2,236 stars without the hot ones.

## 10. Sources

- [Yang and Liu 2019](https://export.arxiv.org/abs/1903.01056v1): the Kepler flare catalogue (read through
  VizieR, catalogue J/ApJS/241/29).
- [MAST](https://mast.stsci.edu/): the Kepler light curves.
