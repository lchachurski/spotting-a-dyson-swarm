# Test 03: 159 Kepler planets on short orbits around small cool stars

| | |
|---|---|
| Idea | 2, sunlit corridor |
| Status | done |
| Dates | 16 November 2026 |
| Data | Kepler 30-minute light curves from MAST for the 123 stars cooler than 4,500 K that have planets or candidates on orbits of 5 to 20 days: 159 planets (NASA Exoplanet Archive, cumulative Kepler list) |
| Cost | expected: about 0.9 GB, a few minutes; no money. Real: 94 seconds |
| Tool | `corridor/corridor.py` version 2 and `corridor/search.py`, unchanged |
| Result in one line | No planet scores above chance. With this, all 610 Kepler planets that get between 0.2 and 5 times Earth's light have been tested (corrected on 2 December: 609 of 612, see section 9). For these short transits Kepler's 30-minute sampling lets only swarms far inside be tested well. |

## 1. Question

The same as [test 01](test-01-kepler-695-planets.md), for the planets the first two tests left out that could
still be somebody's home: around a small cool star a planet gets as much light as Earth on an orbit of days or
weeks.

## 2. What each reading predicts

As in test 01.

## 3. Data

Kepler planets and candidates by the light they receive (*Known*, counted from the catalogue; Earth = 1):

| | Planets | Covered by |
|---|---|---|
| 0.2 to 5 times Earth's light, orbit longer than 20 days | 592 | tests 01 and 02 |
| Less than 5 times Earth's light, orbit of 5 to 20 days | 18 | this test |
| All planets on orbits of 5 to 20 days around stars cooler than 4,500 K | 159 | this test (the 18 are among them) |
| Orbits of 20 days or less around warmer stars | about 2,700 | not run: these planets get many times Earth's light |

## 4. Method

As in test 01, version 2 of the tool, nothing changed.

Pilot of four planets first (Kepler-1649 b and c, Kepler-560 b, Kepler-296 d): no errors. It showed the limit
of this test. These transits last 1 to 3 hours, and the tool leaves out 1.5 hours beyond the transit on each
side. A swarm at 0.3 of the planet's distance gives ramps of 2.3 times the transit's length, a swarm at 0.5
ramps as long as the transit. So for the shortest transits only swarms far inside leave any ramp to measure.

## 5. Results

10:09 to 10:10 on 16 November: 159 planets in 94 seconds; 158 have a score. The planets pass in front of
their stars 60 to 250 times in the four years.

| | |
|---|---|
| Score at the transits: median, 90%, 99%, highest | 0.5, 1.6, 3.2, 3.9 |
| Score from chance alone: median, 90%, 99%, highest | 0.5, 1.9, 2.7, 3.9 |
| Threshold | 5.0 |
| Planets above it | 0 |

Which shapes could be tested, and how well:

| Swarm at | Planets testable | Noise of the bump height, median | Mean score of all planets |
|---|---|---|---|
| 0.15 | 158 | 31 ppm | −0.09 ± 0.09 |
| 0.2 | 157 | 34 ppm | −0.08 ± 0.08 |
| 0.3 | 153 | 45 ppm | −0.08 ± 0.08 |
| 0.4 | 132 | 68 ppm | 0.00 ± 0.09 |
| 0.5 | 53 | 111 ppm | −0.01 ± 0.14 |

How small a bump would have reached the threshold:

| Swarm at | Planets | Swarm blocking 0.03% of the light | 0.1% | 1% | Median smallest bump |
|---|---|---|---|---|---|
| 0.2 of the planet's distance | 157 | found for 86 | 147 | 157 | 174 ppm |
| 0.3 | 153 | found for 42 | 131 | 153 | 231 ppm |
| 0.5 | 53 | found for 1 | 6 | 51 | 547 ppm |

## 6. What it rules out, and what it cannot

- For these planets a swarm at 0.2 to 0.3 of the planet's distance blocking 0.1% of the starlight would have
  been found for most of them (table above).
- Swarms at half the planet's distance could be tested for a third of the planets only, and swarms further out
  for none.
- The stars are faint, and several of the planets nearest to Earth's conditions are the faintest of all
  (Kepler-1649, magnitude 17).

## 7. Open points

- A smaller margin around short transits would let more shapes be tested. It would have to be checked for
  leaking transit edges first.
- About 2,700 Kepler planets on short orbits around warmer stars were not run. They receive many times
  Earth's light, so they are far from the idea's "home planet".
- The TESS planets around small stars (197 on orbits of 5 to 40 days) are not run; the tool reads Kepler
  files only.

## 8. How to reproduce

    cd corridor
    caffeinate -i ../flarestack/.venv/bin/python corridor.py batch --list targets_cool_5to20.txt --out out_cool_5to20
    ../flarestack/.venv/bin/python search.py out_cool_5to20

## 9. Corrections and changes

- **2 Dec 2026, 20:15.** "All 610 Kepler planets that get between 0.2 and 5 times Earth's light" was wrong in
  two ways, found while the paper was read sentence by sentence. Counted again from the saved catalogue
  (*Worked out*, printed by `paper-2-sunlit-corridor/figures/make_figures.py`): 612 planets and candidates get
  0.2 to 5 times Earth's light. The three samples hold 609 of them (474 on orbits longer than 100 days, 118 on
  orbits of 20 to 100 days, 17 on orbits of 5 to 20 days). The other three are on orbits shorter than 5 days
  around very cool stars (K02704.01, K04290.01, K06863.01) and were not run. The 610 was 592 plus the 18 of the
  table in section 3, and that row counts planets that get *less than 5 times* Earth's light: one of the 18
  (K03138.02) gets 0.16. Of the 609, 602 have a score. No result changes: every limit in the paper is counted
  over the 602. The table in section 3 is right as it stands; the paper is corrected; the public page still
  says "all 610" and is changed only on the owner's word.

## 10. Sources

- [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/): the cumulative list of Kepler
  planets, candidates and false alarms.
- [MAST](https://mast.stsci.edu/): the Kepler light curves.
