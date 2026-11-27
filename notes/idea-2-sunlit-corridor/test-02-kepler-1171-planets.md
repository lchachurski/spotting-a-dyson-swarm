# Test 02: 1,171 Kepler planets on orbits of 20 to 100 days

| | |
|---|---|
| Idea | 2, sunlit corridor |
| Status | done |
| Dates | 14 November 2026 (written up 16 November) |
| Data | Kepler 30-minute light curves from MAST for the 1,061 stars of the 1,171 planets and candidates with orbits of 20 to 100 days (NASA Exoplanet Archive, cumulative Kepler list: 721 confirmed, 450 candidates) |
| Cost | expected: about 7.8 GB streamed and deleted, about 12 minutes; no money. Real: 8.1 GB in 444 seconds; no money |
| Tool | `corridor/corridor.py` version 2 and `corridor/search.py`, unchanged from [test 01](test-01-kepler-695-planets.md) |
| Result in one line | No planet scores above chance. All 1,161 planets taken together do not lean towards a bump either. A swarm at 0.3 of the planet's distance that blocks 0.1% of the starlight would have been found for 84% of the planets, one that blocks 0.03% for 32%. |

## 1. Question

The same as test 01, on planets with shorter orbits. They pass in front of their star 15 to 70 times in
Kepler's four years where the planets of test 01 pass 3 to 14 times, so a much smaller bump can be seen, and
whether it repeats can be checked for nearly all of them.

## 2. What each reading predicts

As in test 01.

## 3. Data

Kepler planets and candidates by length of orbit (*Known*, counted from the catalogue):

| Orbit | Planets | Stars | Typical transit | Transits in four years | Status |
|---|---|---|---|---|---|
| Longer than 100 days | 695 | 681 | 8.0 hours | about 6 | test 01 |
| 50 to 100 days | 388 | 378 | 6.2 hours | about 21 | this test |
| 20 to 50 days | 783 | 745 | 4.9 hours | about 48 | this test |
| 10 to 20 days | 898 | 850 | 3.7 hours | about 106 | not run |
| Up to 10 days | 1,961 | 1,657 | 2.5 hours | about 316 | not run |

Orbits of 20 to 100 days are where a planet of a star smaller and cooler than the Sun gets about as much
light as Earth does.

## 4. Method

As in test 01, version 2 of the tool (masks fitted to the dips). Nothing was changed for this test.

One thing differs in effect: with many transits close together, the comparison phases of one transit lie only
a few days from the next real transit. If a real bump were there, a little of it would leak into the
comparisons and make the test slightly harder to pass, not easier.

Pilot before the run, three planets: Kepler-106 d (24 days, 55 transits used), Kepler-264 b (41 days, 32) and
Kepler-538 b (82 days, 17). Scores −0.7, −0.7 and 2.2; noise of the bump height 15 to 30 ppm; 3 to 6 seconds
each.

## 5. Results

### 5.1 The run

14 November, 18:25 to 18:32: 1,171 planets in 444 seconds, 8.1 GB streamed and deleted, no errors. 1,161 have
a score; for 10 no transit was usable. Usable transits per planet: 29 at the median; 17 planets have fewer
than 4. For 59 planets the mask is wider than the listed duration gives.

### 5.2 The search

`corridor/search.py`, table `corridor/out_20to100/search.csv`.

| | |
|---|---|
| Score at the transits: median, 90%, 99%, highest | 0.6, 1.9, 3.5, 5.0 |
| Score from chance alone: median, 90%, 99%, highest | 0.7, 1.9, 3.1, 5.4 |
| Threshold | 5.9 |
| Planets above it | 0 |

The highest is K02384.01 (candidate, 62.7 days) at 5.0: +107 ppm from 19 transits. Chance alone reached 5.4.

13 planets score below −4 at some shape, 3 below −6: dips that reach beyond even the fitted mask, as in
test 01.

### 5.3 All planets together

A lane too weak to show at any one planet could still show in the average of many. The mean score over all
planets, shape by shape (a population of weak lanes would lift it above zero):

| Swarm at | This test: at the transits | This test: chance draws | Test 01: at the transits | Test 01: chance draws |
|---|---|---|---|---|
| 0.15 | −0.02 ± 0.03 | −0.01 ± 0.03 | +0.01 ± 0.05 | −0.01 ± 0.04 |
| 0.2 | −0.03 ± 0.03 | −0.02 ± 0.03 | 0.00 ± 0.04 | −0.03 ± 0.04 |
| 0.3 | −0.02 ± 0.03 | −0.05 ± 0.03 | −0.04 ± 0.04 | −0.02 ± 0.04 |
| 0.4 | −0.04 ± 0.04 | −0.05 ± 0.03 | −0.04 ± 0.05 | −0.02 ± 0.04 |
| 0.5 | −0.04 ± 0.04 | −0.05 ± 0.03 | −0.02 ± 0.05 | 0.00 ± 0.04 |
| 0.65 | −0.08 ± 0.04 | −0.05 ± 0.04 | −0.07 ± 0.06 | +0.01 ± 0.05 |

Nothing is lifted. Half of the planets come out above zero and half below, at the transits as at the chance
phases.

### 5.4 How small a bump would have reached the threshold

| Swarm at | Planets | Swarm blocking 0.01% of the light | 0.03% | 0.1% | 1% | Median smallest bump |
|---|---|---|---|---|---|---|
| 0.2 of the planet's distance | 1,153 | found for 92 (8%) | 554 (48%) | 1,009 (88%) | 1,139 (99%) | 200 ppm |
| 0.3 | 1,136 | 43 (4%) | 358 (32%) | 950 (84%) | 1,125 (99%) | 217 ppm |
| 0.5 | 1,014 | 1 | 59 (6%) | 423 (42%) | 992 (98%) | 298 ppm |

About three times smaller bumps than in test 01, where the median was 558 ppm for a swarm at 0.3.

## 6. What it rules out, and what it cannot

- For these 1,161 planets: a swarm between the planet and its star, with a clear lane, at 0.2 to 0.3 of the
  planet's distance and blocking 0.1% of the starlight, would have been found for 84 to 88% of them; one
  blocking 1% for 99%.
- A swarm at half the planet's distance is harder: 42% at 0.1% of the light, 98% at 1%.
- Beyond about 0.65 of the planet's distance the ramps hide behind the transit, as in test 01.
- Whether the standard Kepler processing could have flattened a bump is discussed in
  [test 01](test-01-kepler-695-planets.md), section 5.6. Here the bumps are shorter still (a transit of 5 hours
  gives 1.2 days for a swarm at 0.3), so the worry is smaller.
- The sample is planets that happen to transit, around stars of every kind.

## 7. Open points

- Planets on orbits shorter than 20 days were not run. For them the swarm would sit very close to the star.

## 8. How to reproduce

    cd corridor
    caffeinate -i ../flarestack/.venv/bin/python corridor.py batch --list targets_20to100.txt --out out_20to100
    ../flarestack/.venv/bin/python search.py out_20to100

## 9. Corrections and changes

None yet.

## 10. Sources

- [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/): the cumulative list of Kepler
  planets, candidates and false alarms.
- [MAST](https://mast.stsci.edu/): the Kepler light curves.
