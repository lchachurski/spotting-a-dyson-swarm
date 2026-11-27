# Test 01: pilot on one star, GJ 1243

| | |
|---|---|
| Idea | 1, flare reflex |
| Status | done |
| Dates | 13 November 2026 |
| Data | Kepler 1-minute light curves of GJ 1243 (KIC 9726699), 312 days; TESS 2-minute light curves of the same star (TIC 273589987) |
| Cost | a few minutes; nothing kept but the result files in `flarestack/out/`; no money |
| Tool | first version of `flarestack.py` for the figure on the page; version 2 and `afterglow.py` for the scores |
| Result in one line | Ordinary afterglow fading over about 3 hours. No step. |

## 1. Question

Does the method work at all on a star with thousands of recorded flares, and what does an ordinary flare star
look like in the hours after its big flares?

## 2. What each reading predicts

As in [test 02](test-02-tess-3169-stars.md): a swarm gives a level step with a sudden end, the same after every
big flare. An ordinary star gives a glow that fades and is stronger after bigger flares.

## 3. Data

GJ 1243 is a small red star that Kepler watched once a minute. Davenport and others 2014 counted more than
6,100 flares on it (*Known*). The tool found 1,799 with its own, stricter rule (*Worked out*).

## 4. Method

First version (the figure on the page): the biggest 5% of flares, of which 61 had no other big flare nearby;
the hours after the flare ended were averaged; noise from the same recipe at 6,000 random moments.

Version 2 (the scores): as in test 02.

## 5. Results

First version, extra brightness after the flare ended:

| Hours after the flare | Extra brightness | Noise | Reading |
|---|---|---|---|
| 10 min to 1 h | +0.214% | ±0.015% | afterglow |
| 1 to 3 h | +0.070% | ±0.012% | afterglow, fading |
| 3 to 8 h | +0.015% | ±0.013% | nothing |

The afterglow fades all the way and is stronger after bigger flares. No step.

Version 2:

| | Kepler data | TESS data |
|---|---|---|
| Flares found | 1,799 | 202 |
| Usable big flares, short window set | 37 | 28 |
| Score, short and long window set | 0.80 and 1.42 | 0.56 and −0.76 |
| Smallest fake step found again, 3 h | 0.3% | 0.075% |
| Smallest fake step found again, 6 h | 0.2% | 0.05% |

Both are far below the threshold of 5.

## 6. What it rules out, and what it cannot

- In the first version a step of about 0.1% lasting 6 hours would have stood out of the average by eye. That
  is three times coarser than the 0.03% of the simulation in chapter 1, because the star flickers by itself.
- The full search is stricter, because a step must also pass four more checks: it finds a 6-hour step again
  only from 0.2% in the Kepler data.
- A step shorter than about 3 hours could not be told from the fading afterglow.

For scale (*Worked out*, for a small red star giving 0.005 of the Sun's output): a flat panel sits at 27 °C
at 0.086 AU, where a gas cloud arrives 1.2 to 8.9 hours after the flare; at 151 °C at 0.043 AU (0.6 to 4.5
hours); at about 700 °C at 0.008 AU. So steps of a few hours are what a room-temperature swarm would give.

## 7. Open points

The figure on the page still shows the first version's numbers. It is labelled as the first trial. It could be
redrawn from the version-2 run for one method throughout.

## 8. How to reproduce

    cd flarestack
    .venv/bin/python flarestack.py star --mission kepler --id 9726699 --plot
    .venv/bin/python flarestack.py star --mission tess --id 273589987 --plot
    .venv/bin/python afterglow.py out

The first version of the tool was replaced and is not kept.

## 9. Corrections and changes

- **13 Nov.** Scores changed from 0.96 and 0.70 to 1.42 and 0.56 when each star got its own fixed random
  numbers. The scores move by a few tenths with the random numbers; both remain far below the threshold.

## 10. Sources

- [Davenport and others 2014](https://arxiv.org/abs/1411.3723v1): more than 6,100 flares on GJ 1243.
- [MAST](https://mast.stsci.edu/): the Kepler and TESS light curves.
