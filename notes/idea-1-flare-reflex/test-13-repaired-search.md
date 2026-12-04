# Test 13: the search run again on all stars, with its checks repaired

| | |
|---|---|
| Idea | 1, flare reflex |
| Status | done. No star passes |
| Date | 28 November 2026 |
| Data | saved records only: the 2,678 TESS stars of `flarestack/out_v3` and the 2,236 Kepler stars of `flarestack/out_kepler`. Nothing downloaded |
| Cost | machine time: 42 minutes for the simulated searches (10 cores) and 46 minutes for the search itself (11 cores); the Mac was on battery for the first part and on mains for the second. AI work: part of the day's sitting. No money |
| Tool | `flarestack/afterglow.py` with `FLARESTACK_REPAIR=1`; `flarestack/out_luck/run_repaired.sh` and `run_repaired_search.sh` |
| Result in one line | With the three repairs and a pass mark set against simulated afterglows (9.2 for TESS, 8.3 for Kepler), no star passes all five checks. Nine stars score above the marks and each fails a check. The four stars flagged before score 7.7, 6.9, 6.0 and 5.3, all below the marks. The upper limits come out a little weaker and cleaner. |

## 1. Question

Asked by the owner on 28 November: "we should probably rerun this experiment for all the stars that we had
initially run it for". The review of the paper had found three gaps in the search ([test 12](test-12-luck-check.md),
section 5.4), and the false-alarm check had shown that its pass mark was too low. What does the search give
with the gaps closed and the pass mark set properly?

## 2. What each reading predicts

| | The repaired search |
|---|---|
| The earlier flagged stars were false alarms | no star passes; the scores of the real stars look like those of simulated afterglows |
| A reflex exists in some star | a star passes all five checks above the new mark, and does so again with other random draws |

## 3. Data

The saved curves around each star's big flares and its no-flare curves, as in tests 05, 09 and 12.

## 4. Method

Three repairs in `afterglow.py`, switched on with `FLARESTACK_REPAIR=1` (without it the published search comes
out unchanged, number for number; checked on five stars):

1. **Steadier calibration.** 200 no-flare sets behind each score (120 for each half) where there were 40 (30).
2. **Halves at one end.** The smaller and the bigger half of a star's flares, and the earlier and the later
   half, are fitted with the end of the step that the full sample chose. Before, each half chose its own.
3. **Half turns rejected.** A step that ends between 1 hour before and 2 hours after a multiple of half the
   star's turn fails. Before, only whole turns counted.

The pass mark is no longer "half a point above the best no-flare score". It is the score that a simulated
star with an ordinary afterglow, real noise and no step reaches, while passing checks 2 to 5, in 1 simulated
search of 20: a simulated control, as in test 12, now run with the repaired checks (400 simulated searches of
each sample). That gives 9.2 for TESS and 8.3 for Kepler.

## 5. Results

### 5.1 The pass mark

| | TESS | Kepler |
|---|---|---|
| Best no-flare score | 5.24 | 5.61 |
| A mark half a point above it | 5.74 | 6.11 |
| Simulated afterglows that pass all checks at that mark, per search | 1.9 | 1.1 |
| ... at a mark of 7 | 0.52 | 0.36 |
| ... at a mark of 8 | 0.18 | 0.07 |
| Mark at which they pass in 1 search of 20 (used) | 9.2 | 8.3 |

### 5.2 The search

| | TESS | Kepler |
|---|---|---|
| Stars searched | 2,678 | 2,236 |
| Score of the real flares: middle, 99% below, highest | 0.6, 5.6, 12.8 | 0.9, 5.0, 9.1 |
| Stars above the mark | 7 | 2 |
| ... steps that grow with flare size (fail "same every time") | 2 | 2 |
| ... end at a half turn of the star | 2 | 0 |
| ... fewer than 12 flares, cannot be split | 3 | 0 |
| Pass all five checks | 0 | 0 |
| Highest score among stars that pass checks 2 to 5 | 6.9 | 6.8 |

The nine stars above the marks: TIC 157835109 (12.8, 9 flares, ends at a half turn), TIC 388081074 (11.9, bigger
flares 609 ppm, smaller none), TIC 450060052 (10.2, 10 flares), TIC 78055893 (9.7, 10 flares), TIC 150188736
(9.4, 160 against 419 ppm), TIC 250602194 (9.3, 10 flares, ends at a half turn), TIC 404012623 (9.3, 10 flares),
KIC 6035535 (9.1, 915 against 3,906 ppm), KIC 11666309 (8.4, smaller half shows nothing). The five TESS stars
with 9 or 10 flares cannot be tested for "same every time" and have never had a second look.

The half-turn rule decides no star (*Worked out* from the saved table on 28 November, evening). The two stars
it turns away above the mark have 9 and 10 flares and would fail for too few flares without it.
TIC 176980970 is below the mark with or without it (7.67 against 9.2), and without the rule the mark could
only be higher. The rule was made after that star had been looked at, so it cannot count against that star.

### 5.3 The four stars flagged before

| | TIC 176980970 | TIC 420113351 | KIC 6219880 | KIC 6290811 |
|---|---|---|---|---|
| Score before (first search) | 7.92 | 8.19 | 6.11 | 6.03 |
| Score now | 7.67 | 6.88 | 6.03 | 5.25 |
| Mark now | 9.2 | 9.2 | 8.3 | 8.3 |
| Checks 2 to 5 now | fails: ends at half a turn | pass | fails: 164 against 64 ppm | pass |

### 5.4 Fake steps found again, and the upper limits

Stars in which a fake step passes all five checks (*Worked out*):

| | TESS, 3 h | TESS, 6 h | Kepler, 6 h |
|---|---|---|---|
| Step of 0.05% | 86 of 1,999 | 37 of 1,624 | 508 of 1,849 |
| 0.1% | 316 | 192 | 1,049 |
| 0.2% | 785 (39%; before: 47%) | 590 | 1,538 |
| 0.5% | 1,442 | 1,137 | 1,760 |

No star passes, so the limits are clean in every window (95%, 3 divided by the number of stars):

- TESS: fewer than 0.38% of testable stars have a step of 0.2% lasting 3 hours (before: 0.32%); 0.21% one of
  0.5%; for steps of 6 hours 0.51% and 0.26%.
- Kepler: fewer than 0.59% have a step of 0.05% lasting 6 hours; 0.29% one of 0.1%; 0.20% one of 0.2%.

## 6. What it rules out, and what it cannot

- **No star shows the reflex** at the sizes the search can see. That is the result of the whole idea so far.
- The first search's four stars are not above what ordinary afterglows give. Three are explained; the fourth,
  TIC 176980970, has real extra light that ends at half a turn of its star (test 12).
- It cannot speak about steps shorter than 2 to 3 hours, steps that end at a half turn of the star (rejected
  by design now), stars with fewer than 12 big flares, or swarms that cover less than about 0.05% to 0.2% of
  the star's face (more than a hundred million km²).
- **What the half-turn rule costs** (*Worked out*). In the long window it throws out 12% of all end times in
  the TESS sample on average (the whole-turn rule alone: 3%) and 1% in the Kepler sample; in the short window
  3% and 0.1%. For the 323 TESS stars that turn in 18 hours or less (20% of the testable ones) it throws out
  a third or more; for TIC 176980970 six of the 17 end times, 6.5 to 9.0 h. Three TESS stars in four lose
  nothing. The counts of fake steps in 5.4 include this loss.
- The pass mark rests on simulated afterglows of the kind the search's model describes; test 12 found that
  estimate good to about a factor of two.

## 7. Open points

- The five TESS stars above the mark with 9 or 10 flares: a second look, or more data.
- The check "same after smaller and bigger flares" still cannot fail when the two halves differ by less than
  a factor of two in energy (3 stars in 10).
- The page shows the first search's numbers. Changing it needs the owner's word.

## 8. How to reproduce

    cd flarestack
    out_luck/run_repaired.sh           # simulated searches with the repaired checks; gives the pass marks
    out_luck/run_repaired_search.sh    # the search itself; writes stage2_repaired.csv in out_v3 and out_kepler
    cd ../paper && ../flarestack/.venv/bin/python paper_numbers.py   # prints every number above

Printouts: `flarestack/search_tess_repaired.txt` and `flarestack/search_kepler_repaired.txt`.

## 9. Corrections and changes

- **28 Nov, about 19:20.** On the owner's argument that the end at half a turn "could be very well a
  coincidence" and that using it against the idea is "quite convenient": checked in the saved table that the
  half-turn rule decides no star (5.2) and what it costs (6). Nothing was run again.
- **28 Nov.** First written.

## 10. Sources

No new sources.
