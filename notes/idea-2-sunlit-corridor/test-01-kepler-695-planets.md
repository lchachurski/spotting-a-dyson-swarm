# Test 01: 695 Kepler planets on long orbits

| | |
|---|---|
| Idea | 2, sunlit corridor |
| Status | done |
| Dates | 14 November 2026 |
| Data | Kepler 30-minute light curves from MAST, four years each, for the 681 stars of the 695 planets and candidates with orbits longer than 100 days (NASA Exoplanet Archive, cumulative Kepler list: 156 confirmed, 539 candidates) |
| Cost | expected: about 4.7 GB streamed and deleted, about 7 minutes; no money. Real: 4.8 GB in under 4 minutes per run, three runs (first run, fitted masks, less processed data); no money |
| Tool | `corridor/corridor.py` (new) |
| Result in one line | No planet shows a bump that passes the checks, in the standard Kepler data or in the less processed ones. Two score above chance and both rest on a single transit (one is a glitch next to the transit). A swarm at 0.3 of the planet's distance that blocks 1% of the starlight would have been found for 98% of 669 planets, one that blocks 0.1% for 45%. |

## 1. Question

Does any star get brighter around the transits of its long-period planet, in the shape a clear lane through a
swarm would give?

## 2. What each reading predicts

| Reading | Around each transit |
|---|---|
| A swarm with a lane | the star is brighter by a fixed amount for exactly as long as the transit lasts, with a straight ramp up before and down after; the same at every transit; equal on both sides |
| No swarm | nothing tied to the transit; the star's own slow changes fall where they may |
| A white dwarf companion acting as a lens | a short brightening as long as the "transit" itself, with no ramps |
| A dust ring with a gap at the planet | two shallow dips either side of the transit |

## 3. Data

- **Planets.** 695 planets and candidates on 681 stars. Orbits of 117 to 502 days for the middle 80% (median
  254). Transits last 3 to 17 hours (median 8). Kepler's four years hold 3 or more transits for 612 of them, 5
  or more for 405, 8 or more for 232 (*Worked out* from the periods).
- **Stars.** Kepler magnitude 12.5 to 15.7 for the middle 80%: faint, so the noise is high for many.
- **Per star.** About 17 files, 7 MB.

## 4. Method

**The shape is worked out from the idea, not guessed.** Take the swarm at a share f of the planet's distance
from the star. To keep the whole planet in sunlight the lane is a cone; where it cuts the swarm it is a round
hole of (1 − f) star radii. Seen from afar the hole slides across the star's face at f times the planet's
speed. From that (*Worked out*):

| | |
|---|---|
| Star at its brightest | for exactly the planet's own transit duration T, whatever f is |
| Ramp on each side | T (1 − f) / f |
| Whole brightening | T (2 − f) / f |
| Extra light at the top | (share of starlight the swarm blocks) × (1 − f)² |

For the example on the page (f = 0.3, T = 13 hours): ramps of 30 hours, 74 hours in all, and a top of 0.49
times what the swarm blocks. The same numbers as on the page.

**What is fitted.** The planet's own dip sits on the flat top, so the transit is left out, with a margin of
1.5 hours or a fifth of its duration on each side. What remains are the two ramps. For each transit a
straight-ramp shape of unknown height is fitted together with a parabola for the star's own slow changes
(one parabola per unbroken stretch of data), in a window that reaches at least 2 days beyond the ramps. All
transits of a planet share one height. Seven values of f are tried: 0.15, 0.2, 0.3, 0.4, 0.5, 0.65, 0.8.

**Other planets.** Transits of every other object listed for the same star are left out too, false alarms
included.

**How sure.** The same fit is made at 60 other phases of the planet's orbit, where no lane can point at us.
Their scatter is the noise of the height for that star; the score is the height divided by it. One of the 60
is set aside as the "chance draw", as in idea 1.

**Fake bumps.** A bump of known height can be added at every transit before the fit, to see what comes back.

The slow start: one planet (Kepler-22 b), fake bumps on it, 8 planets, then all.

## 5. Results

### 5.1 Pilot: Kepler-22 b

Four usable transits. No bump: −11 ppm at f = 0.3 with a noise of 26 ppm; scores between −1.6 and −0.2 for
all f. With the swarm at 0.8 nothing can be measured: the ramps are shorter than the margin.

Fake bumps come back at exactly the height put in, on both ramps:

| Fake bump | Height found at the same f (true height added to the −11 ppm already there) | Score |
|---|---|---|
| 100 ppm, f = 0.3 | 88.6 ppm | 3.1 (4.0 at f = 0.4) |
| 100 ppm, f = 0.5 | 74.5 ppm | 2.9 |
| 300 ppm, f = 0.2 | 287.1 ppm | 6.7 (9.6 at f = 0.4) |

The score is highest at a neighbouring f when the noise is lower there. So the tool says whether a bump is
there better than how far out the swarm is. Pictures: `corridor/out_pilot/K00087.01.png` and
`K00087.01_fake.png`.

### 5.2 Pilot: 8 planets

5 seconds for all, no errors.

| Planet | Period | Transits used | Best f | Height | Score | Chance draw | Noise at f = 0.3 |
|---|---|---|---|---|---|---|---|
| Kepler-126 d | 100 d | 15 | 0.3 | +9 ppm | 0.4 | 3.4 | 22 ppm |
| Kepler-132 e | 110 d | 7 | 0.4 | −36 ppm | −1.7 | 0.2 | 19 ppm |
| Kepler-539 b | 126 d | 11 | 0.3 | +511 ppm | 1.0 | 1.8 | 454 ppm |
| Kepler-103 c | 180 d | 6 | 0.5 | +11 ppm | 0.7 | 1.1 | 24 ppm |
| Kepler-1514 b | 218 d | 7 | 0.15 | +153 ppm | 1.8 | 1.0 | 98 ppm |
| Kepler-62 f | 267 d | 3 | 0.5 | +36 ppm | 0.7 | 0.9 | 53 ppm |
| Kepler-86 b | 283 d | 5 | 0.2 | +39 ppm | 0.0 | −0.3 | 81 ppm |
| Kepler-90 h | 332 d | 2 | 0.15 | +243 ppm | 2.1 | 1.7 | 123 ppm |

Nothing stands out. Quiet bright stars reach a noise near 20 ppm; Kepler-539, a spotted star, 454 ppm.

### 5.3 All 695 planets

14:46 to 14:50: 695 planets in 214 seconds, 4.8 GB streamed and deleted, no errors. 693 have a score; 2 have
no usable transit. Usable transits per planet: 21 planets with 1, 37 with 2, 191 with 3, 444 with 4 or more.

Search (`corridor/search.py`, table `corridor/out/search.csv`):

| | |
|---|---|
| Score at the transits: median, 90%, 99%, highest | 0.7, 2.2, 4.0, 32.0 |
| Score from chance alone: median, 90%, 99%, highest | 0.7, 2.1, 3.5, 5.8 |
| Threshold | 6.3 |
| Planets above it | 3 |
| Pass every check | 0 |

The scores at the transits look like the scores from chance: same median, same spread.

The three above the threshold:

| Object | What the tool says | Second look |
|---|---|---|
| K03761.01 (candidate, 165 d, a 31-hour dip of 2.4%) | score 32, "bump" of 4.6%, down before the transit and up after it: not on both sides | A masking fault. The heights swing from −37,000 to +46,000 ppm with f. The dip is deeper, longer or later than the catalogue says, so part of it lies outside the mask. |
| K05896.01 (candidate, 434 d) | score 7.3, +990 ppm at f = 0.65, up on both sides, 3 transits: too few to check repeats | The three transits give +341, +237 and +2,874 ppm. One transit carries it. The idea says the same at every transit. |
| K01192.01 (candidate, 1,295 d) | score 7.1, +620 ppm at f = 0.15 from the single usable transit | At the other f, with both transits: −10, +99, −228, −308 ppm. One event at one shape. |

Next below: K08279.01 at 5.6 (three transits giving +920, +744, −314 ppm).

How small a bump would have reached the threshold:

| Swarm at | Planets | Swarm blocking 0.1% of the light | 1% | 10% | Median smallest bump |
|---|---|---|---|---|---|
| 0.2 of the planet's distance | 691 | found for 387 | 670 | 691 | 559 ppm |
| 0.3 | 691 | 305 | 670 | 691 | 570 ppm |
| 0.5 | 646 | 60 | 582 | 646 | 738 ppm |

### 5.4 Second look at the three, by eye (18:10)

Pictures in `corridor/out_look/`.

- **K03761.01.** A dip of 6% that starts two days before the listed time and runs far beyond the listed 31
  hours. Not a planet's transit as listed; a masking fault, fixed in 5.5.
- **K05896.01.** Transit by transit (`K05896.01_epochs.png`): the first two are flat. At the third there is a
  burst of erratic points, up and down by 0.2 to 0.4%, just before and inside the transit, in the standard
  and in the less processed data alike. That is a glitch in the record, not a ramp.
- **K01192.01.** Its single usable transit sits on a slow ramp of 1% in the less processed data (10,116 ppm),
  which the standard processing took out almost wholly (621 ppm). An instrument drift.
  (1 December: for a brightening of 14.5 days this reason does not separate the readings. What does: the
  transit's data are one stretch between two gaps, and the two transits differ. Test 04, section 5.6, point 4.2.)

### 5.5 The run that stands: masks fitted to the dips (18:11)

In the first run 17 planets had strongly negative scores: part of their dip lay outside the mask, because the
dip is wider than the catalogue says or comes early or late. The tool now measures each dip: all transits
are laid on top of each other, and the dip reaches as far out as the folded curve stays clearly low (beyond 3
sigma and at least half as deep as the transit). The mask is the wider of that plus an hour and the old one.
For 67 planets the mask grew.

| | First run | With fitted masks |
|---|---|---|
| Planets with a score | 693 | 689 |
| Score at the transits: median, 90%, 99%, highest | 0.7, 2.2, 4.0, 32.0 | 0.7, 2.2, 3.9, 7.3 |
| Score from chance alone: highest | 5.8 | 5.8 |
| Threshold | 6.3 | 6.3 |
| Above it | 3 | 2: K05896.01 and K01192.01, both described in 5.4 |
| Pass every check | 0 | 0 |

- K03761.01 fell from 32 to 0.6.
- **Repeat test.** The 618 planets whose masks did not change came out with exactly the same numbers as in
  the first run, four hours earlier. The other 77 changed because their own mask grew (67) or that of another
  object of the same star (10).
- 15 planets still score below −4 at some shape (K03761.01 and K05625.01 most of all): their dips reach
  beyond even the fitted mask. A bump could hide there; a negative score cannot be mistaken for one.

How small a bump would have reached the threshold:

| Swarm at | Planets | Swarm blocking 0.1% of the light | 1% | Median smallest bump |
|---|---|---|---|---|
| 0.2 of the planet's distance | 678 | found for 384 (57%) | 661 (97%) | 546 ppm |
| 0.3 | 669 | 304 (45%) | 655 (98%) | 558 ppm |
| 0.5 | 612 | 59 (10%) | 558 (91%) | 723 ppm |

Usable transits per planet: 23 with 1, 38 with 2, 183 with 3, 445 with 4 or more.

### 5.6 The less processed data (18:15)

The standard Kepler light curves have instrument drifts removed. Could that have flattened a bump? Two answers.

**What the processing does** (*Known*, Tenenbaum and others 2014): it splits each light curve into changes
faster than 2 hours, changes between 2 hours and 21 days, and changes slower than 21 days, and corrects each
band on its own. The bumps looked for here are short next to 21 days:

| Swarm at | Bump lasts: median | 90% of planets below | Longest | Longer than 10 days |
|---|---|---|---|---|
| 0.15 | 4.1 days | 8.6 days | 17.9 days | 39 planets |
| 0.3 | 1.9 days | 3.9 days | 8.2 days | none |
| 0.5 | 1.0 day | 2.1 days | 4.4 days | none |

So for a swarm at 0.3 or further out the bump lies well inside the middle band, where only drifts shared by
many stars are taken out (*Worked out* from the transit durations; that a bump would survive there is a
*Guess*, not tested).

**The same search on the less processed data** (`--flux sap`, results in `corridor/out_sap/`): 688 planets
with a score. Those data are much rougher: one planet's chance score reached 70, so the usual threshold is
useless there. Seven planets score 6.3 or more. Transit by transit:

| Object | Less processed, each transit (ppm) | Standard, each transit (ppm) | Reading |
|---|---|---|---|
| K01192.01 | 10,116 | 621 | one transit on an instrument ramp |
| K01032.01 | 8,481 | 247 | the same |
| K07847.01 | 11, −60, −3,858, 5,256 | −5, 290, 2,108, −825 | jumps, not the same twice |
| K05896.01 | 493, 210, 3,811 | 341, 237, 2,874 | the glitch of 5.4 |
| K08063.01 | 380, 1,137, 6,240 | 127, −12, −655 | one transit carries it |
| K05775.01 | 1,792, 256, 692 | 351, 252, 119 | up at all three, weak in the standard data (score 1.8) |
| K01574.02 | 604, 1,484, 460, 203 | −124, −14, 106, 136 | up at all four in the less processed data only |

K01574.02 (Kepler-87 c) is the one that looks like "a bump the processing removed": up at all four transits,
8.7 days long, gone in the standard data. Looked at transit by transit (`K01574.02_epochs.png`), three of its
four transits fall within a few days of the monthly gaps in Kepler's record (26, 34, 51 and 60 days into
their quarters; the gaps come near days 31 and 62), and the extra light in the less processed data is the
slow drift that follows each gap. An instrument effect. K05775.01 is weak in both. (2 December: not in the less processed data, where its
score is 7.15; its first transit sits on a step of 0.2% that the standard processing takes out. See test 04,
section 5.7, point 5.2.)

No candidate in the less processed data either.

## 6. What it rules out, and what it cannot

- For these planets: a swarm between the planet and its star, with a clear lane, at 0.2 to 0.5 of the
  planet's distance and blocking 1% of the starlight or more, would have been found for 91 to 98% of them. At
  0.1% of the light it would have been found for 45% (swarm at 0.3), 57% (at 0.2) or 10% (at 0.5).
- It cannot rule out thinner swarms, or swarms beyond about 0.65 of the planet's distance, whose ramps hide
  behind the transit.
- Swarms far inside (0.15 of the planet's distance) give bumps of 4 to 18 days. For the 39 planets where that
  is longer than 10 days the standard processing may have taken part of it out.
- The sample is planets that happen to transit. The bump can be seen from about 6 times more directions than
  the transit; stars without a known transiting planet were not searched.
- For the 244 planets with one to three usable transits a bump cannot be checked for repeating.

## 7. Open points

- Whether the standard processing leaves a days-long bump untouched is argued in 5.6, not measured. A
  measurement would need a bump put into the raw pixels and the Kepler pipeline run over it.
- The less processed data cannot serve as a second search as they are: drifts after every gap in the record
  pass for bumps. A baseline that knows those drifts would be needed.
- With the swarm at 0.8 of the planet's distance or beyond, the ramps hide behind the transit's margin.
- Transit times are taken from the catalogue. Planets whose transits come early or late by hours would smear
  the ramps.

## 8. How to reproduce

    cd corridor
    ../flarestack/.venv/bin/python corridor.py targets
    ../flarestack/.venv/bin/python corridor.py star --koi K00087.01 --plot --out out_pilot
    ../flarestack/.venv/bin/python corridor.py star --koi K00087.01 --plot --out out_pilot --inject 150:0.3
    caffeinate -i ../flarestack/.venv/bin/python corridor.py batch --list targets.txt
    ../flarestack/.venv/bin/python search.py out
    caffeinate -i ../flarestack/.venv/bin/python corridor.py batch --list targets.txt --out out_sap --flux sap    # the less processed data
    ../flarestack/.venv/bin/python search.py out_sap

## 9. Corrections and changes

- **14 Nov, 18:11.** The mask follows the dip actually seen, not only the listed duration (5.5). The first run
  had flagged K03761.01 at a score of 32 because of this. A first version of the dip measure took the slow
  changes of a spotted star for a dip 30 hours wide (Kepler-539 b); it now also asks that the dip be at least
  half as deep as the transit. Tested on 14 planets before the rerun.
- **14 Nov, 18:15.** Results of the first run are kept in `corridor/out_v1/` on the laptop only; the tables in
  the repository are those of the run with fitted masks.

## 10. Sources

- [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/): the cumulative list of Kepler
  planets, candidates and false alarms, with periods, transit times and durations.
- [MAST](https://mast.stsci.edu/): the Kepler light curves.
- [Tenenbaum and others 2014](https://arxiv.org/abs/1311.0248): how the standard Kepler processing splits a
  light curve into three bands by time scale (section on PDC).
