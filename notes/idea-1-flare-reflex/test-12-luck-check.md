# Test 12: how often does a fading afterglow pass for a step by luck?

| | |
|---|---|
| Idea | 1, flare reflex |
| Status | done. The answer, and the review of the paper that followed it, change how the two open stars are read: KIC 6219880 is explained, and TIC 176980970 points to its own star |
| Date | 28 November 2026 |
| Data | saved records only: the 2,678 TESS stars of `flarestack/out_v3` and the 2,236 Kepler stars of `flarestack/out_kepler`. Nothing downloaded |
| Cost | machine time: about 2 hours of wall clock on 5 to 10 processor cores (three variants of each whole-sample run, the two stars in depth, and the checks of section 5.4). AI work: part of the sitting that wrote the paper. No money |
| Tool | `flarestack/extra/luck_check.py` and `flarestack/extra/review_checks.py` (both new) |
| Result in one line | A fading afterglow lifts the score by itself, which the search's calibration on no-flare curves never saw. Made-up afterglows with each star's own noise give 1.0 star per TESS search and 1.6 per Kepler search that pass all five checks by luck. We found two in each. Both open stars also lose their pass when single flares are left out. The review of the paper then showed that KIC 6219880 is an ordinary afterglow that lasts longer after its bigger flares, and that the extra light of TIC 176980970 ends at half a turn of the star far more exactly than luck gives (1.5% of lucky steps), which points to the star itself and not to luck or a swarm. |

## 1. Question

Open since 24 November (journal; test 11, section 7): "How often an ordinary fading afterglow passes for a
step by luck was never measured." It was the first open point of the paper's outline. On 28 November the
owner asked for the paper to be produced without stopping ("Do whatever you need"), so the check was run first.

The search sets its threshold with curves that hold no flare. Every real flare leaves a fading afterglow
behind. So the question is whether a fade, with the star's own noise on top and no step in it, gets through
the five checks more often than no-flare curves do.

## 2. What each reading predicts

| | Made-up fades with noise |
|---|---|
| The search's calibration is sound | score like no-flare curves: about none above the threshold in a whole search |
| A fade lifts the score by itself | scores well above those of no-flare curves; some stars pass every check in a typical search |

## 3. Data

The saved curves around each star's big flares and its no-flare curves, as the search used them (tests 05 and
09). The stars left out of the searches stay left out.

## 4. Method

This is a simulated control, the standard way to measure how often a search raises a false alarm. No real
data are changed, and nothing made here enters the search's results. For each star and window set
(`extra/luck_check.py`):

1. The search's own fade-only fit to the star's real flares is taken as the truth: the standard flare shape
   and the two slow tails, at the fitted strengths. It holds no step. For a star with a step-like excess this
   is the fade that comes closest to its data.
2. The two time constants are moved off the search's grid, each by a random factor of up to e^±0.25, so that
   the search cannot fit the made-up fade exactly, as it cannot fit a real one exactly.
3. The star's own no-flare curves are added, at the same rotation phase where the search has them.
4. The made-up star goes through the search and all five checks, with the calibration and the threshold of
   the real search.

This is done 400 times for every star, so that each repetition is one made-up search of a whole sample, and
20,000 times and more for the two open stars. Variants: time constants left on the grid; each flare's slow
tails multiplied by random factors (spread 0.5 in the natural logarithm); no fade at all, for comparison.

For the two open stars also: every flare left out in turn, and the flares drawn again with repeats 1,000
times (bootstrap), each time through the whole search.

The made-up fades are of the kind the search's own model can describe. Real afterglows that the model cannot
describe (TIC 420113351 in test 09) come on top. So the numbers below are the least that luck produces.

## 5. Results

### 5.1 The two open stars, 20,000 made-up curves of each kind

| | TIC 176980970 (real score 7.92, threshold 6.67) | KIC 6219880 (real score 6.11, threshold 5.97) |
|---|---|---|
| No-flare curves alone: middle score, 99% below, highest | −0.14, 3.61, 5.81 | −0.63, 2.96, 5.19 |
| ... above the threshold | 0 | 0 |
| The star's fitted fade plus noise: middle score, 99% below, highest | 2.43, 5.71, 9.02 | 2.16, 5.19, 8.17 |
| ... above the threshold | 37 (9 pass every check) | 49 (31 pass every check) |
| ... at least the real score | 3 (1 passes every check) | 38 (25 pass every check) |
| Second run, other random numbers: above the threshold | 30 (10 pass) | 36 (20 pass) |
| ... at least the real score | 0 | 26 (12 pass) |
| Time constants on the grid: above the threshold; at least the real score | 39 (9 pass); 2 (0 pass) | 47 (30 pass); 39 (24 pass) |
| Fade differing from flare to flare: the same | 28 (5 pass); 2 (0 pass) | 63 (26 pass); 38 (14 pass) |

- **A fade lifts the score by about 2.5.** The fitted fade of TIC 176980970 is a slow tail of 0.19% that
  fades with a time constant of 5 hours. With it in the data the middle score is 2.4 where no-flare curves
  give −0.1. *Worked out*, why: the step and the fade compete for the same light, and noise that a fade alone
  cannot follow (its strength cannot go below zero) is taken up by trading one against the other.
- It does not matter whether the fade sits on the search's grid or between its points, or whether it is the
  same after every flare.
- **KIC 6219880 is ordinary by this measure.** Its own fade passes every check at its real score or higher
  about once in 1,100 tries (37 of 40,000). There are 1,865 testable Kepler stars.
- **TIC 176980970 is rarer.** Its own fade passes every check in 19 of 40,000 tries and reaches its real score
  in 1 of 40,000. With 200,000 more tries (`out_luck/run_deep.sh`): 94 of 240,000 pass every check, once in
  about 2,600, and 6 of 240,000 do so at the real score or higher, once in 40,000.

### 5.2 All stars: 400 made-up searches of each sample

| | TESS | Kepler |
|---|---|---|
| Stars | 2,678 | 2,236 |
| Score of made-up fades with noise: middle, 99% below | 0.66, 5.02 | 0.79, 4.68 |
| Score of the real flares: middle, 99% below | 0.61, 5.99 | 0.85, 5.06 |
| Score of no-flare curves (the search's controls): middle, 99% below | −0.30, 2.99 | −0.26, 2.96 |
| Stars above the threshold in one made-up search | 10.6 (real search: 33) | 8.5 (real search: 16) |
| Stars that pass all five checks in one made-up search | 1.02 ± 0.05 (real search: 2) | 1.62 ± 0.06 (real search: 2) |
| Made-up searches with no such star | 37% | 16.5% |
| ... with one or more | 63% | 83.5% |
| ... with two or more | 27.5% | 46% |
| ... with a star that passes at the real score of the open star or higher | 27% (7.92) | 78% (6.11) |
| Share of the lucky passes that come from the 50 stars that give most | 71% | 48% |

- **Made-up fades reproduce the scores of real stars.** The middle and the spread of the real scores are those
  of fades with noise, not those of no-flare curves. The threshold was set on the wrong kind of curve and is
  too low.
- **About one star per TESS search and 1.6 per Kepler search pass all five checks by luck.** We found two in
  each, and one of each pair has already been explained as an afterglow (tests 05 and 09).
- The real searches have more stars above the threshold than the made-up ones (33 against 11, 16 against 8).
  The surplus is most likely afterglows that the model cannot describe; nearly all of them fail a shape check.
- The lucky passes come mostly from stars with strong afterglows and little noise. TIC 176980970 is not one of
  them: in 400 made-up searches it passed in none. That is why its own number in 5.1 is small while a pass at
  its score somewhere in the sample is common.

Variants, stars that pass all five checks in one made-up search (*Worked out*):

| | TESS | Kepler |
|---|---|---|
| Time constants off the grid (the main run) | 1.02 | 1.62 |
| Time constants on the grid | 0.84 | 1.48 |
| Fades that differ from flare to flare | 0.90 | 1.19 |
| The main run, if the threshold were 6.0 | 1.9 | 1.6 |
| ... if it were 7.0 | 0.8 | 0.5 |
| Threshold at which a lucky pass turns up in 1 search of 20 | 10.7 | 8.8 |

### 5.3 One flare left out, and flares drawn again

| | TIC 176980970 (14 flares) | KIC 6219880 (15 flares) |
|---|---|---|
| Score with one flare left out | 5.60 to 7.50, always below the 7.92 of all 14 | 4.79 to 6.74 |
| Still passes all five checks | 7 of 14 (5 below the threshold, 1 not level, 1 not repeatable) | 1 of 15 (12 below the threshold, 2 not the same every time) |
| End of the step with one flare left out | 7.5 hours every time | 5.0 hours every time |
| Flares drawn again 1,000 times: middle score, two thirds between | 6.61, 4.90 to 7.96 | 5.19, 3.57 to 6.61 |
| ... above the threshold | 48% | 29% |
| ... passes all five checks | 13% | 14% |
| ... same end of the step | 84% | 92% |
| ... height of the step, two thirds between | 0.098% to 0.152% | 0.011% to 0.017% |

- Both stars owe their pass to their particular set of flares. Take any one flare away from TIC 176980970 and
  it passes half the time; from KIC 6219880, once in fifteen.
- The time at which the extra light ends is steadier than the pass itself.

### 5.4 What the review of the paper added (28 November, `extra/review_checks.py`)

Three reviewers read the draft of the paper. Their main points were checked here with our own runs and hold.

- **The score depends on the random draws of its own calibration.** The same stars and flares with 60 other
  seeds: TIC 176980970 scores 7.3 ± 0.5 (6.0 to 7.9; the published 7.92 is the highest of 61) and passes all five
  checks in 80% of the runs; TIC 420113351 7.3 ± 1.6, 52%; KIC 6219880 6.0 ± 0.6, 62%; KIC 6290811 5.6 ± 0.5, 17%.
  The list of flagged stars is one draw.
- **KIC 6219880 is explained.** The check "same after smaller and bigger flares" lets each half choose its own
  end of the step and never compares the two ends. Its smaller flares: 164 ppm until 5.0 hours. Its bigger
  flares: 89 ppm until 8.5 hours. With the end at 5.0 hours for both the heights are 164 and 64 ppm, a factor of
  2.6, and the star fails the check. In the 3.4 hours after the "end" the bigger eight flares still show
  +126 ± 47 ppm and the smaller seven −91 ± 50 ppm (3.1 sigma apart), rising with flare energy (rank
  correlation 0.65, chance 0.009). The light lasts longer after bigger flares: an afterglow.
- **The same check on TIC 176980970 does not explain it.** With the end at 7.5 hours for both halves: 1,058 and
  1,520 ppm, ratio 0.70, a pass. Its smaller half taken alone prefers an end at 6.0 hours.
- **A star's own made-up fades are not a fair picture of every star.** In the long window 22 of 1,624 testable
  TESS stars score above all 400 of their own made-up fades, where 4 would by chance. So "its own odds times the
  number of stars" (the 5% of section 6 as first written) cannot be used. It is withdrawn; the 27% stands.
- **The made-up searches are an estimate, good to about a factor of two, and not a lower limit.** Stars that
  meet checks 2 to 5 at a score of 5.0 or more: TESS real 2, made-up 4.2; Kepler real 7, made-up 4.2.
- **Where lucky steps end.** Of 1,235 made-up fades of TIC 176980970 that score 4.5 or more, the false step ends
  at 2.5 or 3.0 hours in 61%, at 9.5 to 10.5 hours in 19%, and at 7.0 or 7.5 hours, next to half a turn of the
  star (7.34 hours), in 1.5%. Luck rarely ends a step where this one ends. A swarm has no reason to end it there
  either. Something tied to the star's turn would end the average of many flares there, but not every flare at
  the same time: see the last point of this section.
- **Shapes on the average of the 14 flares, 3 to 12 hours** (18 half-hour points, lower is better): a step 8.6;
  a fade 19.5; a swing at the star's turn, locked to the flares, 16.6; nothing 48.7. With the star's noise a
  true fade loses to a step by that much in 3 of 2,000 tries, a true swing in 34 of 2,000. After the step the
  average sits at −400 ± 330 ppm (7.5 to 12 hours), where a step predicts zero and a fade a positive value.
- **The same level in every flare, or bumps at different times?** Asked by the owner on 28 November: batches of
  a swarm on different orbits could turn one after another, so that single flares show the extra light at
  different times and only the average shows a step; and nature's own later flares ("aftershocks") would go up
  and down. Both make single flares differ from each other by more than the noise. Measured on the 14 flares
  in three stretches of 1.5 hours between 3 and 7.5 hours (`review_checks.py timing`; one flare is good to
  about 0.2% per stretch): the scatter is what noise alone gives if every flare holds the same level (larger
  in 54% and 70% of 4,000 tries). One bump of 1.5 hours per flare at a random time gives a scatter this small
  in 0.3% of tries; one bump of 3 hours in 4%. So the extra light is a steady level after each big flare: no
  aftershocks, and no batches switching at different times. A swarm would have to turn all at once, early, and
  hold for hours, which is the less sensible behaviour (the owner's own point of 25 November).
- **Not tested, named by the astrophysics reviewer:** light in spectral lines (H-alpha, calcium) and loops
  standing above the surface, which fade more slowly than the flash and stay in view until the star's turn
  hides them. Two colours cannot tell this from uncovered starlight; a spectrum can.

- **Light that turns with the star, against one length for every flare.** The owner's objection of
  28 November, afternoon: a hot spot "would appear in different places and end at different time", so the
  star's turn does not explain a step that ends at the same time after every flare.
  [Test 11](test-11-half-turn-check.md) had measured this on 24 November, and the review's reading of the
  half-turn match was taken over without being set against it. Now measured on the search's own average as
  well (`review_checks.py turn`; saved record, with each flare's place in the turn from test 11). Chi-square
  on the 18 half-hour points, lower is better; the step has 8.6:

  | Light that turns with the star | Chi-square | If it were the truth, noise makes it look this much like a step in |
  |---|---|---|
  | A cloud anywhere around the star: lengths spread evenly up to half a turn | 18.9 | 0.7% of 4,000 tries |
  | A patch anywhere on the surface, dimmer when seen near the star's edge | 24.3 | none of 4,000 tries |
  | Lengths spread evenly up to any limit (best: 9.0 hours) | 14.3 | 1.1% |
  | A patch on the spotted side, at the places measured in test 11 | 20.1 | 0.4% |

  If the step is the truth, gaps this large come up in 21 to 32% of tries: the average looks the way a step
  looks. Flare by flare (3 to 7.5 hours; one flare is good to 1,305 ppm): the same level in every flare fits
  with 13.4; light only while a patch on the spotted side is in view fits with 18.3, and a true patch looks
  that wrong in 0.6% of tries. The 8 flares whose patch would be gone before 5.25 hours show +1,660 ± 581 ppm
  at 5.25 to 7.5 hours (2.9 sigma), as in test 11. *Worked out.* All of it is for this one star and takes no
  account of its having been picked out of 2,009. A cloud high above the surface or near the star's pole stays
  in view longer or never sets; it escapes these checks, but then the turn does not end its light at half a
  turn either. For the same end every time, each flare would have to go off at the same point of its patch's
  way across the star's face.


### 5.5 Could the other real stars give the luck figure? (the owner's question, 28 November, 23:41)

The owner asked whether a random-number function may spread its numbers differently from nature, and whether
the many other real stars could give the luck figure instead.

- **What is random in the control and what is not** (*Known*, from `extra/luck_check.py`). The noise is not
  made up: it is the star's own saved no-flare curves, taken from its real record. The fade is the one fitted
  to that star's real flares. Random numbers choose which no-flare curves are used and move the two time
  constants by a factor of up to e^±0.25. Leaving that move out, or letting the fade differ from flare to
  flare, changes the count of lucky passes little (0.84 to 1.02 per TESS search, section 5.2).
- **What is assumed** (*Known*): the shape of the fade, a standard flare shape with two slow tails. Real
  afterglows that this shape cannot describe exist (TIC 420113351, test 09).
- **Checked against the real stars** (section 5.2 and 5.4): middle score 0.66 made-up against 0.61 real (TESS);
  stars passing all five checks 1.02 against 2 (TESS) and 1.62 against 2 (Kepler); the made-up searches are
  good to about a factor of two.
- **Counting real stars only** (*Worked out*, rough). Of the other 1,998 testable TESS stars, one passed all
  five checks at a score above the 7.92 of TIC 176980970: TIC 420113351 at 8.19, which the second look showed
  to be an ordinary afterglow. One in 1,998 is about one such star in a search of 1,999 stars, or a search
  with at least one in 63 of 100. It rests on one case: the 95% range for a count of one (0.025 to 5.6) gives
  3 to nearly 100 in 100. The 27 of the made-up searches lies inside. For Kepler no other star of the cleaned
  sample reaches the 6.11 of KIC 6219880; KIC 6290811, an afterglow, passed at 6.03, and two hot pulsating
  stars passed at 9.0 and 8.1 before stars that hot were left out.
- **Ranges that follow from "a factor of two"** (*Worked out*, rough; the expected count halved and doubled):
  TIC 176980970, 27 in 100, about 15 to 47; KIC 6219880, 78 in 100, about 53 to 95. The stricter count for
  TIC 176980970 stays at least 3.5 in 100 (test 14).
- **Not done:** a control with no fitted fade at all, in which a star's flares are replaced by real flares of
  other stars. The saved curves would allow it without a download. *Guess:* flares borrowed from different
  stars agree less with each other than one star's own flares do, so such a control would let fewer stars
  pass than nature does.

## 6. What it rules out, and what it cannot

- **Ruled out: that the two stars stand out from what luck gives.** Fades of the kind the search's model
  describes, with real noise, yield as many passing stars as we found. *Worked out.*
- **Ruled out: the search's own claim to a safe threshold.** "Chance alone never scored this high" was true
  for no-flare curves and says little, because a fade lifts the score by itself.
- **Not ruled out: that the extra light of TIC 176980970 is real.** Under its own fitted fade its score is
  reached about once in 40,000 tries (6 of 240,000), and a star passing at its score or higher turns up in 27%
  of made-up searches. (A second count, "about 5%", was withdrawn: section 5.4.)
- **No reading explains its end at half a turn of the star, and the three cannot be put in order by
  calculation.** Luck explains the score (27% of made-up searches) and ends a false step at half a turn in
  1.5% of cases. Light that turns with the star explains why the average is gone after half a turn, but should
  last a different time after each flare, and passes for the step we see in about 1% of tries or fewer (last
  point of 5.4; a swing at the turn period: 1.7%). A swarm: a step of one length is what it predicts, and what
  the search picked this star for; half a turn is then a coincidence of about 1 in 10 (test 03); how likely a
  swarm is to begin with has no number. *Worked out* for the numbers. An order given here earlier on
  28 November ("something on the turning star" first, luck second, a swarm last) was a *Guess* that leaned on
  the 1.5% alone. It is withdrawn (section 9).
- **The end time counts against luck more than against a step of unrelated length** (the owner's argument of
  28 November, evening). For the same two end times, 7.0 or 7.5 h: a lucky false step ends there in 1.5% of
  cases, a real step whose length has nothing to do with the star's turn in 12% (2 of the 17 end times
  tried). Away from half a turn the picture is the same: lucky false steps pile up at the edges of the range
  and end between 4 and 9 h in 16% of cases, against 65% for a step of unrelated length. Both numbers answer
  a question asked after seeing where the step ended, and the 1.5% holds for a fade of the shape the search
  fitted to this star. *Worked out.* It does not touch the 27%: a star scoring like this one somewhere among
  2,000 stars is still what ordinary afterglows give in one search of four. The half-turn rule of the final
  search decides nothing for this star ([test 13](test-13-repaired-search.md), section 5.2).
- **Ruled out: KIC 6219880 as an open case** (section 5.4).
- **Not touched: the upper limits.** They rest on fake steps found again and on finding none above 0.2%
  (TESS) and 0.05% (Kepler). Lucky passes can only add stars, so the limits stand.
- It cannot say how often afterglows that the model does not describe pass. Those come on top.

## 7. Open points

- A search calibrated on made-up fades from the start, star by star, would give each star honest odds. Not
  built.
- The same check with fades of other shapes (for example a slow power-law tail). Not run.
- The page still says that chance alone never scored as high as TIC 176980970, and still shows KIC 6219880 as
  a star "still standing". Both are out of date. Changing the page needs the owner's word.
- A search with the checks repaired (halves compared at a common end; half turns of the star rejected like
  whole turns; a calibration with many more no-flare sets): run the same day,
  [test 13](test-13-repaired-search.md). No star passes.

## 8. How to reproduce

    cd flarestack
    out_luck/run_tess.sh       # 400 made-up searches of the TESS sample, three variants: about 90 minutes on 5 cores
    out_luck/run_kepler.sh     # KIC 6219880 in depth, then the Kepler sample: about 80 minutes on 5 cores
    out_luck/run_dumps.sh      # the two stars: no-flare curves alone, and a second run with other random numbers
    out_luck/run_deep.sh       # 200,000 more made-up curves for TIC 176980970
    .venv/bin/python extra/luck_check.py out_v3 --skip out_v3/left_out.txt --id 176980970 --nsim 20000 --resample 1000
    .venv/bin/python extra/review_checks.py   # section 5.4, about 5 minutes; printout kept in paper/review_checks.txt

Results are in `flarestack/out_luck/` (`*.json`; the star-by-star score arrays of the whole samples are not in
the repository). `paper/paper_numbers.py` prints every number above.

## 9. Corrections and changes

- **28 Nov, about 19:20.** The owner: the end at half a turn "could be very well a coincidence", and "if you
  don't have an explanation of why that is, and I do ... my argument is stronger". On the half turn that
  holds: new point in section 6 (the end time counts against luck more than against a step of unrelated
  length). No new run.
- **28 Nov, 17:10 to 17:27.** The owner: "Interesting that you rate 'something' higher than our idea. Chance I get
  you calculated, but something?", and on the turn: "After flare a hot spot would appear in different places
  and end at different time ... I am not convinced." The owner is right on both. "Something on the turning
  star" had no calculation behind it, and test 11 had already measured that light turning with the star
  should last a different time after each flare, and does not. Withdrawn: the order "something on the turning
  star, then luck, then a swarm" (section 6) and the sentence "Something tied to the star's turn does"
  (section 5.4). Added: the last point of section 5.4 (`review_checks.py turn`). One part of the owner's
  message does not hold: gas held by a star's magnetic field does turn with the star (*Known*: clumps that
  turn with young, fast-turning small stars; section 2.4 of the paper has the two sources). The objection does
  not need it: for gas as for a patch, where it is when the flare goes off sets how long it stays in view.
- **28 Nov, later.** Section 5.4 added after the review of the paper. Withdrawn: "about 5%" for TIC 176980970
  (a count by each star's own odds) and "the least that luck produces" for the made-up searches (they are an
  estimate, not a lower limit).
- **28 Nov.** First written. The Mac ran out of battery at 06:37 during the first run and slept until 09:20;
  the run went on where it had stopped and its numbers are not affected.

## 10. Sources

No new sources. The search and its checks are those of tests 02 to 09.
