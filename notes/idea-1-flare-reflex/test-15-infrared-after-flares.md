# Test 15: the infrared after flares, and dips in the infrared on their own

| | |
|---|---|
| Idea | 1, flare reflex (its third sign: the heat glow falls while the collectors are edge-on) |
| Status | done. No drop found; the infrared rises after flares. For belts and cool swarms: not settled |
| Dates | 3 December 2026 (download), 4 December 2026 (analysis) |
| Data | every single exposure of WISE (2010 to 2011) and NEOWISE (2013 to 2024) at 3.4 and 4.6 micrometres (12 as well in 2010) for the stars of the final search, from the public archive IRSA: 376 MB, 3,245,914 rows. Kept: 3,136,258 exposures of 4,889 of the 4,914 stars. Flare times: the saved records of the search (92,756 flare peaks, the largest flares of each star) |
| Cost | Said beforehand: about 0.4 GB, three to five hours of machine time, two to three hours of AI work (all a *Guess*). It took: 376 MB; machine time about 85 minutes (download 67, positions 7.5, table 1, analysis runs 9); AI work about half an hour on 3 December and about 40 minutes on 4 December, plus one fetch sub-agent (21 thousand tokens). No money |
| Tool | `flarestack/extra/infrared_all.py` (positions, fetch, pack) and `flarestack/extra/infrared_flares.py` (the analysis). Printout: [test-15-printout.txt](test-15-printout.txt) |
| Result in one line | In the hours after the recorded flares of about 250 TESS stars the infrared does not drop. It is brighter by 1.3% (3.4 micrometres) and 0.9% (4.6) in the first hour, still by 0.5% at 4.6 in hours 1 to 4, and back at its earlier level from hour 4 on (4.6 micrometres, hours 4 to 8: +0.02 ± 0.11%). A warm swarm all around the star, of the size in the paper's example, would have lowered it there by 0.84 to 0.92%: at most 24% of these stars can have one. For a belt seen from its plane and for cool swarms both readings predict no visible change at these wavelengths: not settled. Dips in the infrared alone: no more of the swarm's sign than chance and the mirror image give |

## 1. Question

The owner's question of 3 December (21:13): if the collectors turn edge-on, the heat glow of the swarm falls.
Could that step be found in infrared records, with a recorded flare as the clock or without one? Two questions
were put to one download:

- **(b) The flare as the clock.** In the hours after the flares that TESS and Kepler recorded, is the star
  fainter in the infrared than before? Added up over all stars.
- **(a) The infrared alone.** Does any visit of any star hold three or more exposures in a row (three hours or
  more) that are all low, and deeper at 4.6 than at 3.4 micrometres?

## 2. What each reading predicts

Worked out with the paper's own formula (blackbodies; `flarestack/extra/infrared_flares.py`, last block) for
its example: collectors that take f = 0.126% of the light of a star of 3257 K. Change of the star's light while
the collectors are turned; minus = fainter. The star's own uncovered light (+0.126% at every wavelength for an
observer who sees the visible step) is counted. *Worked out*.

| Reading | at 3.4 micrometres | at 4.6 micrometres | at 12 micrometres |
|---|---|---|---|
| Swarm in all directions around the star, 1000 K | −0.43% | −0.92% | −2.6% |
| the same, 600 K | −0.13% | −0.84% | −7.5% |
| the same, 300 K | +0.12% | +0.04% | −14.4% |
| Belt as tall as the stellar disk, seen from its plane, 1000 K | +0.03% | −0.05% | −0.34% |
| the same, 600 K | +0.11% | +0.07% | −0.34% |
| the same, 300 K | +0.13% | +0.13% | −0.10% |
| Ordinary flare star | the flare adds light, then the star is back at its level | the same | the same |

- A swarm's drop lasts as long as the collectors stay turned: 7.5 hours after the peak in the paper's example
  star (TIC 176980970). In the first hours the flare's own light lies on top of it.
- Around a hotter star the same swarm gives more: −1.5 to −1.6% at 4.6 micrometres for 4000 K and −2.8 to
  −3.0% for 5000 K (600 and 1000 K collectors).
- **For a belt seen from its plane and for a cool swarm, a swarm and no swarm predict the same thing at 3.4
  and 4.6 micrometres**: a change of about a tenth of a percent, of either sign, below what this test can see.
  For them the test cannot decide. The wavelength at which the idea predicts a clear drop is 12 micrometres and
  longer, and there the records are too shallow (section 5.5).
- Look-alikes of a drop: an eclipse by a companion (about equally deep in both bands), spots turning into view
  (slow, both bands), and the instrument (section 5.6).
- *Known* about flares in the infrared: five flares of TRAPPIST-1 brightened it by 0.15 to 1.3% at 4.5
  micrometres for tens of minutes (Ducrot and others 2020); four large flares on three other red dwarfs showed
  no change at shorter infrared wavelengths within 0.5 to 1.1% (Tofflemire and others 2012).

## 3. Data

- **Stars**: the 2,678 TESS and 2,236 Kepler flare stars of the final search ([test 13](test-13-repaired-search.md)).
  Positions and motions across the sky from the TESS Input Catalog at MAST: 4,912 of 4,914 (KIC 7117616 and
  KIC 10082605 are not in it).
- **Exposures**: every detection within 6 arc seconds in four tables of IRSA (`neowiser_p1bs_psd`,
  `allsky_4band_p1bs_psd`, `allsky_3band_p1bs_psd`, `allsky_2band_p1bs_psd`). Kept: those within 3 arc seconds
  of where the star was at the time, one per star and exposure: 3,136,258 exposures of 4,889 stars (NEOWISE
  2,831,967; the three phases of the first mission 161,412, 27,026 and 115,853). Exposure times were moved to
  the clock of the TESS and Kepler records (the solar system's centre of mass).
- **Cuts**, per band: magnitude and error present, frame quality above 0, outside the South Atlantic Anomaly,
  no moonlight flag, no artefact flag, not blended. Left: 2,575,129 exposures of 4,761 stars at 3.4
  micrometres, 2,694,010 of 4,809 at 4.6, and 118,398 of 4,649 at 12.
- **Flares**: the peaks in the search's saved files: 92,756 on 4,912 stars. They are the flares the search
  used, the largest of each star, not every flare. TESS flares (2018 to 2024) fall in the NEOWISE years; Kepler
  flares (2009 to 2013) can only meet the first mission (January 2010 to January 2011).
- **How large the flares with exposures are**, in visible light: middle peak height 9.8% for the TESS stars
  (a quarter below 4.0%, a quarter above 25%), 1.5% for the Kepler stars (whose 30-minute sampling flattens
  peaks). *Worked out*.
- The telescope takes one exposure of a star every 95 minutes during a visit, and a visit lasts about a day
  twice a year (longer near the poles of its orbit, where many of these stars are).

## 4. Method

1. **Visits.** A gap of more than 20 days or a change of the mission's phase starts a new visit; a visit
   longer than 10 days is cut into pieces of 10 days.
2. **Windows.** Each exposure is placed by the flare peaks of its star: 0 to 1, 1 to 4, 4 to 8 and 8 to 12
   hours after the most recent peak; "before" = 12 to 1 hours before the next peak and not within 12 hours
   after one; the last hour before a peak is left out; the rest is ordinary.
3. **Baseline.** The middle value (median) of a piece's exposures that are ordinary or "before", at least 4.
   Each exposure in a window after is compared with it; each "before" exposure with the middle value of the
   others, itself left out. Residuals in percent of flux.
4. **Statistic.** The weighted mean residual per window over all flares, minus the mean of the window before.
   Weights 1/sigma², sigma = the larger of the quoted error and the star's own scatter, not below 0.5%.
   Exposures more than 5 sigma from the baseline are left out (sigma clipping, a standard method); the mean of
   all exposures is in the printout beside it.
5. **Error.** Bootstrap over stars (whole stars drawn again with replacement, 2,000 times; a standard method).
6. **Control 1, made-up flare times.** Each star gets as many made-up flares as it has recorded flares near
   exposures, at random times in its visits of the years in which its flares were recorded; exposures near
   real flares are left out. 500 repeats. The mean difference must be zero and its spread must match the
   bootstrap error.
7. **Control 2, a planted signal.** Every exposure of the 1-to-4-hour window is lowered by 1%; the statistic
   must return it.
8. **Single stars.** Stars with 3 or more exposures in the 8 hours after flares whose mean is off by more than
   3 of its errors, counted against the same count with made-up flare times.
9. **The infrared alone.** Exposures good in both bands; a new piece also after 12 hours without an exposure;
   pieces of 8 or more; residuals in units of the star's own scatter. A run = 3 or more exposures in a row all
   lower than 2 scatters at 4.6 micrometres. Counted against the mirrored count (runs of high values) and
   against the count after shuffling each piece's exposures in time (a permutation test, a standard method;
   20 shuffles). A run "of the swarm's sign" is also low at 3.4 micrometres and deeper at 4.6 by more than 2
   errors.

## 5. Results

All numbers from the [printout](test-15-printout.txt). Percent of flux; minus = fainter; ± = bootstrap error.
*Worked out*.

### 5.1 TESS stars: brighter after the flare, then back to the earlier level

Change against the window before (which itself sits at −0.06 ± 0.05% and −0.01 ± 0.06% of the baseline).

| Hours after the peak | Exposures | Flares | Stars | at 3.4 micrometres | at 4.6 micrometres | made-up times below the real value (3.4 / 4.6) |
|---|---|---|---|---|---|---|
| 0 to 1 | 91 / 95 | 81 / 85 | 75 / 78 | **+1.28 ± 0.24%** | **+0.88 ± 0.25%** | 100% / 100% |
| 1 to 4 | 288 / 300 | 259 / 271 | 205 / 214 | +0.16 ± 0.11% | **+0.49 ± 0.13%** | 92% / 100% |
| 4 to 8 | 378 / 395 | 272 / 282 | 219 / 225 | +0.07 ± 0.11% | +0.02 ± 0.11% | 71% / 62% |
| 8 to 12 | 411 / 430 | 305 / 318 | 233 / 241 | −0.04 ± 0.10% | +0.14 ± 0.10% | 34% / 89% |
| 4 to 12 together | 789 / 825 | 334 / 346 | 246 / 254 | +0.01 ± 0.09% | +0.08 ± 0.09% | 53% / 83% |

- In the first hour the stars are brighter in both bands, and at 4.6 micrometres they stay 0.5% brighter for
  hours 1 to 4. None of 500 made-up runs reaches these values. This is the flares' own infrared light.
- From hour 4 on the stars are at their earlier level within about 0.1%. Nowhere is there a drop.
- Without the 21 saturated stars the numbers move by 0.02% at most.

### 5.2 Kepler stars: no clear change; the errors are two to three times larger

| Hours after the peak | Exposures | Flares | Stars | at 3.4 micrometres | at 4.6 micrometres | made-up times below the real value (3.4 / 4.6) |
|---|---|---|---|---|---|---|
| 0 to 1 | 61 / 61 | 57 / 57 | 55 / 55 | +0.39 ± 0.29% | +0.90 ± 0.44% | 78% / 93% |
| 1 to 4 | 225 / 232 | 132 / 136 | 130 / 133 | −0.03 ± 0.26% | +0.17 ± 0.31% | 47% / 65% |
| 4 to 8 | 322 / 330 | 155 / 159 | 151 / 155 | −0.45 ± 0.24% | −0.21 ± 0.30% | 6% / 27% |
| 8 to 12 | 261 / 274 | 133 / 138 | 129 / 134 | −0.27 ± 0.25% | +0.19 ± 0.32% | 17% / 70% |
| 4 to 12 together | 583 / 604 | 164 / 169 | 158 / 163 | −0.37 ± 0.21% | −0.04 ± 0.26% | 6% / 42% |

- The lowest value is at 3.4 micrometres, 4 to 12 hours after: −0.37 ± 0.21%. About 6 in 100 made-up runs are
  as low, and 20 window values were looked at in these two tables, so one such value is what chance gives. Its
  colour is not the swarm's either: a swarm's drop is two to seven times deeper at 4.6 micrometres, and at 4.6
  the stars sit at −0.04 ± 0.26%. With these errors it counts neither way.
- Cold months (January to September 2010) and warm months (October 2010 to January 2011) apart, 4 to 12 hours
  after: −0.33 ± 0.30% and −0.32 ± 0.33% at 3.4 micrometres; +0.07 ± 0.27% and −0.43 ± 0.34% at 4.6.

### 5.3 The controls

- **Made-up flare times**: the mean difference is between −0.02 and +0.01% in every window of the TESS stars
  and between −0.01 and +0.02% for the Kepler stars; the spread agrees with the bootstrap error (TESS stars,
  hours 4 to 8: 0.117 against 0.110 and 0.117 against 0.111).
- **Planted drop of 1%**: returned as −1.00% and −0.97% (TESS stars), −1.00% and −0.89% (Kepler stars; the
  sigma clipping takes a little of it away).
- **Why the clipping**: without it the made-up runs scattered two to four times more than the bootstrap said,
  because of rare wild exposures (one star sat 280% above its level at 4.6 micrometres only, for three
  exposures in a row; an asteroid passing in front of it is my *Guess*). With it the two errors agree. The
  results without clipping are in the printout; they say the same with larger errors.

### 5.4 Single stars

Stars with 3 or more exposures in the 8 hours after flares, mean off by more than 3 errors; in brackets the
count that made-up flare times give for as many stars.

| | Stars | Lower | Higher |
|---|---|---|---|
| TESS, 3.4 micrometres | 134 | 1 (0.8) | 3 (1.0) |
| TESS, 4.6 micrometres | 140 | 0 (0.8) | 3 (0.9) |
| Kepler, 3.4 micrometres | 114 | 4 (2.4) | 1 (1.4) |
| Kepler, 4.6 micrometres | 117 | 4 (1.6) | 2 (1.0) |

- The one low TESS star (TIC 219790151) is saturated (magnitude 6.4, own scatter 13.6%).
- The high TESS stars show the flare itself: TIC 33878971 is 5.3% and 5.7% brighter six minutes after one
  peak, and 5.1% and 11.5% brighter 1.8 hours after another.
- The eight low Kepler stars: seven had their flare in the warm months, when single exposures scatter far
  more (section 5.6), and their curves jump up and down before the flare as well as after it. None is low in
  both bands by 3 errors. With the two phases analysed apart, 0 of 113 stars (3.4 micrometres) and 1 of 117
  (4.6 micrometres; KIC 8784119, three exposures) remain low; there the error per exposure is taken as at
  least 2%, because one phase holds too few exposures of a star to measure its own scatter. Nothing stands
  out.

### 5.5 Twelve micrometres

Only the Kepler stars in the cold months of 2010 have it: 241 exposures in the 12 hours after 57 flares, each
good to 29% (middle value). Hours 4 to 12: +1.3 ± 1.0%. A swarm's drop of a few percent cannot be seen in that.

### 5.6 The infrared alone

2,464,007 exposures good in both bands, 111,641 pieces, 4,510 stars. Own scatter per exposure, middle value:
1.6% at 3.4 and 2.0% at 4.6 micrometres.

| | Low runs | of the swarm's sign | High runs | mirror image (high in both, higher at 4.6) |
|---|---|---|---|---|
| All years | 613 | 80 | 574 | 54 |
| after shuffling | 504 ± 27 | 67 ± 9 | 439 ± 18 | 39 ± 6 |
| Without the warm months | 331 | 31 | 424 | 41 |
| after shuffling | 246 ± 17 | 25 ± 4 | 320 ± 15 | 30 ± 4 |
| Stars measured well (scatter at 4.6 below 3%), without the warm months | 260 | 20 | 330 | 33 |
| after shuffling | 187 ± 17 | 16 ± 4 | 247 ± 19 | 25 ± 4 |

- **The warm months of the first mission make false dips.** From October 2010 to January 2011 the telescope
  had no coolant left. In those months 13.3% of single exposures are lower than 2 scatters at 4.6 micrometres,
  against 4.3% in all other years, and low runs are 25 times as frequent per exposure as in the NEOWISE years
  (294 against 12 per 100,000). 282 of the 613 low runs, and 49 of the 80 of the swarm's sign, come from these
  four months, which hold 4% of the exposures. Their middle depth is 6.2% at 4.6 and 0.7% at 3.4 micrometres.
  *Known*: the archive's own notes say that the photometry of these months is less precise because the
  telescope and detectors were warmer. A star cannot know that the telescope ran out of coolant, so these dips
  belong to the instrument.
- **Outside the warm months there are fewer low runs than high runs** (331 against 424), and runs of the
  swarm's sign are no more frequent than chance and the mirror image give: 31, against 25 ± 4 after shuffling
  and 41 for the mirror image.
- Both kinds of run exceed the shuffled count, so real changes over hours exist in both directions. Among runs
  seen in both bands, 51 low ones are not deeper at 4.6 (25 after shuffling): what eclipses give. 91 high ones
  are not higher at 4.6 (43 after shuffling): what flares give.
- A caution on the colour test: runs are picked by being low at 4.6 micrometres, so noise alone makes them look
  deeper there. That is why the count is set against the mirror image and the shuffled count, which carry the
  same bias, and not against zero.

The ten deepest runs of the swarm's sign among stars measured well, outside the warm months:

| Star | Date | Exposures | Hours | at 4.6 | at 3.4 | Sharp frames |
|---|---|---|---|---|---|---|
| TIC 219771690 | 2024-07-19 | 3 | 3.1 | −12.3% | −2.5% | 1 of 3 |
| TIC 149101411 | 2024-07-16 | 3 | 6.1 | −10.1% | −2.0% | 0 of 3 |
| TIC 55453391 | 2023-06-24 | 3 | 6.2 | −9.5% | −2.4% | all |
| KIC 11128748 | 2015-10-19 | 3 | 4.7 | −8.0% | −2.9% | 1 of 3 |
| TIC 167815117 | 2020-11-24 | 4 | 12.6 | −7.8% | −3.8% | 0 of 4 |
| TIC 207142605 | 2024-06-21 | 3 | 6.1 | −7.4% | −2.1% | 0 of 3 |
| TIC 356900912 | 2024-02-22 | 5 | 9.3 | −7.2% | −3.7% | all |
| KIC 10449437 | 2023-04-12 | 3 | 1.6 | −6.7% | −1.9% | 1 of 3 |
| TIC 233070089 | 2017-04-07 | 3 | 6.3 | −6.6% | −2.0% | 2 of 3 |
| TIC 233211762 | 2010-03-30 | 3 | 3.2 | −5.8% | −2.6% | all |

Four of the ten fall in 2024, the last months of the mission, when low runs were three times as frequent as in
the years before (26 against 4 to 13 per 100,000 exposures; a one-off count). None was looked up: about 25
such runs are expected from chance alone, so a single one cannot be told from chance. What would test one: a
swarm that dims a star by 7 to 12% at 4.6 micrometres must give it far more extra light at 12 micrometres all
the time, which the steady catalogue brightness would show.

### 5.8 Could a dip have eaten part of the flare's infrared rise? (the owner's question of 4 December)

The owner's angle: a flare adds infrared light and a swarm's dip takes some away. In the same hours the two
could cancel, and the rise would then be smaller than the flare alone gives. Tested on the TESS stars with
`flarestack/extra/infrared_vs_visible.py` ([printout](test-15-printout-visible.txt)). *Worked out*.

For every infrared exposure in the 8 hours after a flare, the visible extra light of the star at that same
moment was worked out: while the flare lasts, from its saved peak height and total light (a model: an
exponential fade, because the minute-by-minute curve was not kept); after its end, from the saved 10-minute
curve of that flare (measured). From it follows the infrared rise a flare of that size should give, with the
flare as a blackbody in front of the star at its catalogue temperature (middle value 3,445 K). The answer
depends on the flare's temperature, so three are given: 10,000 K (what flares show in visible light at their
peak), 6,000 K, and 5,300 K (the upper bound that JWST measured for the infrared light of four flares of
TRAPPIST-1; *Known*, Howard and others 2023).

Exposures 0 to 4 hours after the peak, sorted by the visible rise at that moment; last row: the first hour as
a whole. Expected values for flares of 10,000 / 6,000 / 5,300 K:

| Visible rise at that moment | Exposures (3.4 / 4.6) | Seen at 3.4 | Expected at 3.4 | Seen at 4.6 | Expected at 4.6 |
|---|---|---|---|---|---|
| below 0.5% (mean 0.10%) | 242 / 250 | +0.15 ± 0.12% | +0.02 / +0.03 / +0.04% | +0.35 ± 0.13% | +0.01 / +0.03 / +0.04% |
| 0.5 to 2% (mean 1.0%) | 84 / 90 | +0.40 ± 0.19% | +0.14 / +0.30 / +0.38% | +0.63 ± 0.26% | +0.14 / +0.30 / +0.39% |
| 2 to 10% (mean 4.6%) | 33 / 33 | +1.35 ± 0.31% | +0.56 / +1.17 / +1.52% | +1.04 ± 0.40% | +0.49 / +1.08 / +1.43% |
| above 10% (mean 21%) | 14 / 16 | +3.39 ± 0.66% | +1.89 / +3.97 / +5.14% | +3.22 ± 0.83% | +1.65 / +3.63 / +4.77% |
| the first hour (mean 5.1%) | 91 / 95 | +1.28 ± 0.24% | +0.53 / +1.11 / +1.44% | +0.88 ± 0.25% | +0.45 / +0.98 / +1.29% |

- **The infrared rise follows the visible rise step by step.** Whether it is more or less than expected
  depends on the flare temperature put in: about twice the 10,000 K value, about the 6,000 K value, and
  somewhat below the 5,300 K value (first hour: −0.16 ± 0.24% at 3.4 and −0.41 ± 0.25% at 4.6 micrometres).
- **So in the first hour this comparison cannot decide.** Between the published flare temperatures the
  expected rise at 4.6 micrometres changes threefold (0.45 to 1.29%), and the rise seen (0.88%) lies in
  between. With the coolest of them, a dip of up to about 0.9% at 4.6 micrometres on every star could hide
  there (0.41 + 2 × 0.25). Both readings predict what was seen: not settled.
- **Where the flare's light is weakest, a dip would show most.** In the exposures taken within four hours of
  the peak when the visible flare light was already below 0.5% (first row), the infrared is not low,
  whatever the flare temperature. A dip of 0.84% on every star would need a hidden glow of 1.2% there, twelve
  times the visible rise at that moment. A glowing patch that is hotter than the star's surface can give at
  most about as much infrared rise as visible rise (0.86 times for a patch of 3,600 K).
- **The two colours.** A dip is two to seven times deeper at 4.6 than at 3.4 micrometres. In hours 1 to 4
  the 4.6-micrometre band is the one with more extra light (+0.48 against +0.16%), not less.
- **By the size of the flare** (the idea's second sign: a flare's own glow grows with the flare, a dip does
  not). After the smallest third of the flares the infrared is not low in hours 1 to 4 (+0.06 ± 0.23% and
  +0.59 ± 0.21%) nor in hours 4 to 8 (+0.19 ± 0.18% and 0.00 ± 0.15%).
- **In one line**: from hour 1 on there is no sign of a hidden dip. In the first hour the comparison with
  visible light cannot decide, because the temperature of these stars' flares in the infrared is not known.
- What would settle it: one flare followed minute by minute in the infrared, where a dip's sharp end stands
  out from a smooth fade; or 12 micrometres and beyond, where the dip of warm collectors is 3 to 9 times
  deeper and the flare's own light about the same.

### 5.9 Why is the rise larger than the usual model gives? (the owner's question of 4 December, 10:20)

The first version of section 5.8 used a flare of 10,000 K only and found the infrared rise about twice as
large as expected. The owner asked why: something blocking the visible light, the distance, the model, or
something hidden?

- **Not distance or dust.** Dust between the star and us dims visible light more than infrared light. But the
  comparison is in percent of the same star's own light in each colour: the flare and the star are dimmed
  alike, so the percentages do not change. *Worked out*.
- **Not something blocking the visible light.** For the same reason anything in front of the whole star
  changes nothing; it would have to cover the flaring spot more than the rest of the disk, on some 250 stars
  at once. And the idea itself predicts more visible light after a flare (the step), not less.
- **The model's flare was too hot for the infrared.** *Known*: flares show about 9,000 to 10,000 K at their
  peak in visible light, but JWST found the near-infrared light of four flares of TRAPPIST-1 to fit a
  blackbody below 5,300 K (Howard and others 2023), and energetic flares of that star are put at 3,500 to
  4,000 K (Shapiro and others 2026). Cooler light has a larger infrared share. *Worked out* for the middle
  star (3,445 K): a flare adds 0.11 of its visible rise at 3.4 micrometres if it is 10,000 K, 0.22 at 6,000 K,
  0.29 at 5,300 K, 0.61 at 4,000 K and 0.86 at 3,600 K (0.09, 0.21, 0.27, 0.59, 0.85 at 4.6 micrometres).
- **What the stars show**: in the first hour 0.25 at 3.4 and 0.18 at 4.6 micrometres (1.28 / 5.08 and
  0.88 / 5.02), as for flare light of roughly 6,000 K. That lies between the hot light seen in visible bands
  and the cool light JWST saw in the infrared.
- **The share grows as the flare fades**, as light that cools would do: at 3.4 micrometres 0.16 of the
  visible rise when that is above 10%, 0.29 at 2 to 10%, 0.40 at 0.5 to 2% (0.15, 0.23, 0.63 at 4.6).
- **Hours 1 to 4**: the visible afterglow is 0.33% at the moments of the exposures. The infrared is up by
  0.16 ± 0.11% at 3.4 and 0.48 ± 0.13% at 4.6 micrometres. Light at 4,000 K gives 0.20%, and the most a
  glowing patch can give is about 0.33%. The 4.6-micrometre value is 1.2 errors above that. Nothing more is
  needed to explain it.
- **So**: the usual model was wrong for the infrared in a known way, and nothing needs to be hidden. The price
  is in section 5.8: since the right flare temperature for these stars is not known, the first hour cannot
  show or exclude a dip.
- Not checked, and each could shift the numbers a little: other stars inside TESS's large pixels make a
  flare's visible rise look smaller than it is; the stand-in for the visible light while the flare lasts;
  red dwarfs are not blackbodies.

## 6. What it rules out, and what it cannot

**Rules out** (TESS stars, 4.6 micrometres, hours 4 to 8: +0.02 ± 0.11%): a mean drop of more than 0.21% at two
errors.

- If every one of these stars had a warm swarm all around it of the example's size, the mean would be −0.84 to
  −0.92%. That is ruled out by about 8 errors.
- **At most 24% of these stars** can have such a swarm that stays turned through hours 4 to 8 after these
  flares (0.205 / 0.84; 22% for 1000 K collectors).
- Put as light taken: the glow at 4.6 micrometres is about 8 times the share of the star's light that 600 to
  1000 K collectors take. So the test would have seen collectors taking about 0.03% of the light on every
  star. The belt of the paper's example takes 0.002 to 0.017%.

**Cannot say** (blind spots):

- **A belt seen from its plane**, the case in which the visible step shows at all: change of about ±0.1% at 3.4
  and 4.6 micrometres, of either sign. Both readings predict what was seen. Not settled.
- **Cool swarms** (300 K): their glow lies at 12 micrometres and beyond, where these records are too shallow.
- **A reaction shorter than 4 hours**: in the first four hours the flare's own light is there (0.5% at 4.6
  micrometres in hours 1 to 4), and a smaller drop under it cannot be fully separated from it. Section 5.8
  looked for such a hidden drop: no sign of one from hour 1 on; in the first hour it cannot be decided.
- **A swarm on a few stars**: the average cannot see it, and a single star needs a drop of 5 to 9% to stand
  out with three exposures.
- **The Kepler stars**: errors of 0.2 to 0.3%; no limit worth stating.
- **Flares outside the files**: only each star's largest flares are in them. Hours after smaller flares sit in
  the baseline; if a swarm reacted to those too, the baseline would be a little low and a drop a little
  under-measured.
- **The infrared alone** reaches only dips of about 5% or more in a single star, lasting three hours or more.

## 7. Open points

- **A side result, neither for nor against the idea**: the infrared light of flares is measured here in the
  paper's own sample (1.3% at 3.4 and 0.9% at 4.6 micrometres in the first hour, after flares of 10% middle
  height in visible light). It has the sign opposite to a swarm's drop.
- **The paper on idea 1** says that existing data cannot test the infrared sign. After this test that holds
  for belts and cool swarms; for warm swarms all around the star there is now a limit. Whether the paper
  should say so is the owner's decision; nothing was changed.
- The Kepler stars at 3.4 micrometres, 4 to 12 hours after: −0.37 ± 0.21% (section 5.2). Within chance, noted.
- Not done: the flares split by size; hot and cool stars apart (a hotter star would show a deeper drop); the
  ten runs of section 5.6 looked up one by one.
- Which of the archive's two releases of the warm months the table holds was not checked. The earlier release
  had offsets at 4.6 micrometres of up to 11% that changed with time (*Known*, the archive's notes).

## 8. How to reproduce

```
cd flarestack
.venv/bin/python -I extra/infrared_all.py positions      # 1.7 MB, 7.5 minutes
.venv/bin/python -I extra/infrared_all.py fetch --batch 200    # 376 MB, 67 minutes; can be stopped and started again
.venv/bin/python -I extra/infrared_all.py pack           # one table, 70 seconds
.venv/bin/python -I extra/infrared_flares.py > ../notes/idea-1-flare-reflex/test-15-printout.txt    # 2.5 minutes
```

Section 5.8: `.venv/bin/python -I extra/infrared_vs_visible.py > ../notes/idea-1-flare-reflex/test-15-printout-visible.txt` (5 seconds).

The downloads and the table are in `flarestack/data_ir/` (not in the repository). The analysis also writes
`data_ir/all/test15_window_exposures.csv` (every exposure in a window) and `test15_runs.csv` (every run).

## 9. Corrections and changes

- 4 December: the first run had no clipping, and its two error estimates disagreed (section 5.3). Sigma
  clipping was added, and the made-up flare times were limited to the years of the star's recorded flares.
- 4 December: the warm months were analysed apart after they turned out to hold nearly half of all low runs
  (section 5.6).
- 4 December, later: section 5.8 added on the owner's question (a dip hidden under the flare's own infrared
  light). Its first run had a slip: exposures before the start of a saved visible curve were given the mean
  of the whole curve. Found from the impossible result (a negative visible rise after flares) and repaired;
  nine exposures with unreliable saved curves (off by more than −2% or +20%) are left out.
- 4 December, 10:25: **a claim of section 5.8 taken back.** Its first version said that the infrared rise is
  "larger than expected, not smaller" and that a dip of at most about 0.6% could hide in the first hour. Both
  rested on a flare of 10,000 K, taken from memory and not looked up. The owner asked why the rise was larger
  than expected; the look-up showed that flares are far cooler in the infrared (below 5,300 K, JWST). With that
  temperature the rise seen is a little below the expected one, and a dip of up to about 0.9% could hide.
  Sections 5.8 and 5.9 now give all three temperatures and say that the first hour cannot decide.
- The first count of 3 December (458 and 319 exposures in the four hours after a flare) was made before the
  cuts. With the cuts and a valid baseline it is 379 and 286 at 3.4 micrometres.
- The reach guessed on 3 December (0.1 to 0.2%) came out at 0.11% for the TESS stars and 0.24 to 0.30% for the
  Kepler stars.
- The swarm numbers worked out by hand on 3 December (glow of 1.05%, 0.96%, 0.08% at 4.6 micrometres and
  0.56%, 0.25%, 0.004% at 3.4) are confirmed by the script.

## 10. Sources

Opened in this project:

- The data: [IRSA's table access service](https://irsa.ipac.caltech.edu/TAP/sync) (four tables named in
  section 3) and [MAST's catalogue service](https://mast.stsci.edu/api/v0/invoke) for the TESS Input Catalog.
  Used directly, on 3 December.
- [WISE Post-Cryo Release Explanatory Supplement, introduction and cautionary notes (2013 release)](https://irsa.ipac.caltech.edu/data/WISE/docs/release/All-Sky/expsup/sec8_1di.html):
  the dates of the warm months (29 September 2010 to 1 February 2011), poorer precision from the higher
  temperatures, the single-exposure table keeps noise and artefacts. Opened 4 December.
- [WISE Post-Cryo Preliminary Release Explanatory Supplement, introduction (2012 release)](https://irsa.ipac.caltech.edu/data/WISE/docs/release/All-Sky/expsup/sec8_1d.html):
  offsets of up to 2% at 3.4 and 11% at 4.6 micrometres that change with time. Opened 4 December.
- [Ducrot and others 2020, arXiv 2006.13826](https://arxiv.org/abs/2006.13826): five flares of TRAPPIST-1 at
  4.5 micrometres. Opened 3 December.
- [Tofflemire and others 2012, arXiv 1111.1793](https://arxiv.org/abs/1111.1793): four large flares, no change
  at shorter infrared wavelengths. Opened 3 December.
- [Howard and others 2023, arXiv 2310.03792](https://arxiv.org/abs/2310.03792), "Characterizing the
  Near-infrared Spectra of Flares from TRAPPIST-1 During JWST Transit Spectroscopy Observations" (the abstract,
  through the fetch tool, 4 December): four flares, 0.6 to 3.5 micrometres, continuum below 5,300 K.
- [Shapiro and others 2026, arXiv 2601.00386](https://arxiv.org/abs/2601.00386), "Molecular hydrogen controls
  the temperatures of flares on TRAPPIST-1" (the abstract, through the fetch tool, 4 December): energetic
  flares at 3,500 to 4,000 K; typical solar flares peak around 9,000 to 10,000 K.
