# Test 08: the scatter rule kept deep cliffs out of the search. Rule 9, and fake cliffs put through every rule

| | |
|---|---|
| Idea | 3, colour cutoff |
| Status | done. A fault of the search, found and repaired. No star above a bar |
| Dates | 20 November 2026 (01:47 to 02:14) |
| Data | As tests 04 to 07; nothing new was read |
| Cost | expected: under 10 minutes of machine time, no download, about an hour of AI work. Real: about 9 minutes of machine time on six cores (two scans of half a minute, two judging runs of under a minute, fake cliffs 5 minutes, deeper fake cliffs 1.5 minutes); no money. The Mac was on battery, 41% before and 36% after |
| Tool | `cutoff/extra/search7.py`, `extra/fake_cliffs7.py`, `run_search7.sh`; a switch in `extra/search4.py` that is off unless search7 sets it |
| Result in one line | Since test 02 a star was judged only if its images scatter by 4% or less around a smooth curve without a cliff. A star with a deep cliff fails that rule, and the fake cliffs of tests 02 to 07 never went through it. So the search as it stood found a cliff hiding 20% of the light in 28 to 47% of stars, where we had printed 96 to 100%, and one hiding 30 to 50% in fewer than a fifth. Rule 9 measures the scatter around the star's best curve, cliff allowed. With it a cliff hiding 20 to 50% is found in 91 to 100% of stars of the six patches. Of 13,811 stars that had failed the rule, 2,476 are let in and 2,307 judged. None is above a bar. |

## 1. Question

Does every rule of the search let a star with a cliff through? And if one does not, what did the search
really find, and what does it find once the rule is repaired?

## 2. What each reading predicts

This test is about the search, not about a star. What it can show:

- If the rules are sound, a fake cliff put through all of them is found as often as tests 02 to 07 printed.
- If a rule throws out stars for having a cliff, the share found falls as the cliff gets deeper, which no sound
  search does.

For the stars that the repaired rule lets in, the readings are those of every earlier test: a swarm gives a
step that holds at neighbouring cutoffs, in every visit and in the star's core, and that stars of the same
kind do not have. A star's own bands give a step that stars of its colour share.

## 3. Data

The measurements of tests 02 to 04 (`out_patch_<name>/rows.npy`, 7.7 GB on disk) and the scans and lists of
tests 04 to 07. Nothing was downloaded.

## 4. Method

### 4.1 How the fault was found

While sizing a search inside the blind gap (journal, 20 November, 01:38), I listed the rules a star passes
before it is judged and compared the list with what a faked star goes through in `fake_cliffs3.py` to
`fake_cliffs6.py`. A faked star was scored, put through the rule against brief changes and through the two
checks of test 07. It was not put through two rules that decide whether a star is judged at all:

- the scatter rule: 4% or less around the smooth curve (`search3.py`, `search4.py`);
- the rule against changes between visits: 3% or more and 5 times the uncertainty, in either detector.

Both are measured against a curve that has no cliff in it.

### 4.2 Rule 9, fixed before any star was looked at

- For a star that fails the scatter rule and passes the others (70 images, 6 to 90 mJy, not crowded), the
  scatter is measured again around its best curve: the one without a cliff, or the one with a cliff at any
  trial cutoff that the search uses, whichever gives the lowest scatter. A cliff of either sign counts.
- If that scatter is 4% or less, the star is let in.
- A star let in goes through every standing rule (changes between visits, brief changes, Gaia's record, the
  two checks of test 07) and is scored against the look-alikes of the standing search, which stay as they
  were. No score of the 434,176 stars judged before changes.
- The stars let in form a class of their own, because they were chosen for being fitted well by a cliff. Their
  bars are set the way all bars are: by the Kepler field, the highest score among its stars let in plus half
  a point, and never below the standing bar of the zone.

### 4.3 Fake cliffs through every rule

`fake_cliffs7.py` takes the same 3,000 judged stars per patch, the same cutoffs and the same depths as test
07, and counts three things for each:

1. as printed in test 07: the two rules not applied. This gives the tables of test 07 again, number for number;
2. the search as it stood: both rules applied;
3. the search with rule 9. Here the best curve is the best of the three trial cutoffs next to the fake one,
   which can only undercount.

A second run does the same for cliffs hiding 30, 40 and 50%, in 1,000 stars per patch.

## 5. Results

### 5.1 What a cliff does to the scatter

1,500 judged stars of the patch `mid`; scatter around the smooth curve without a cliff, at the middle star.

| Light hidden | 0.90 µm | 0.98 µm | 1.20 µm | 1.30 µm | 1.45 µm |
|---|---|---|---|---|---|
| none | 2.19% | | | | |
| 10% | 2.90% | 2.96% | 2.90% | 2.83% | 2.69% |
| 15% | 3.51% | 3.59% | 3.54% | 3.45% | 2.83% |
| 20% | 4.18% | 4.25% | 4.11% | 4.03% | 2.61% |
| 30% | 5.50% | 5.66% | 4.96% | 4.98% | 2.64% |

At 1.45 micrometres the scatter stays low: few images lie redder than the cutoff, and the fit drops them as
outliers.

### 5.2 Share of faked stars that the rule as it stood threw out

| Light hidden | 0.90 µm | 0.98 µm | 1.20 µm | 1.30 µm | 1.45 µm |
|---|---|---|---|---|---|
| Six patches, 10% | 0 to 1% | 0 to 1% | 2 to 4% | 0 to 2% | 0 to 1% |
| Six patches, 15% | 9 to 14% | 9 to 16% | 25 to 34% | 15 to 24% | 6 to 13% |
| Six patches, 20% | 55 to 66% | 60 to 70% | 55 to 66% | 52 to 64% | 12 to 21% |
| Kepler field, 10% | 4% | 5% | 12% | 10% | 6% |
| Kepler field, 15% | 17% | 22% | 52% | 48% | 30% |
| Kepler field, 20% | 46% | 58% | 78% | 79% | 44% |

The rule against changes between visits sets aside at most 0.1% of the faked stars at any depth. It is not
the problem.

### 5.3 Share of stars in which a sharp fake cliff is found

Six patches away from the Milky Way: lowest to highest patch.

| Light hidden | Count | 0.90 µm | 0.98 µm | 1.20 µm | 1.30 µm | 1.45 µm |
|---|---|---|---|---|---|---|
| 10% | as printed | 54 to 72% | 67 to 79% | 47 to 65% | 33 to 55% | 8 to 19% |
| | as the search stood | 54 to 72% | 67 to 79% | 46 to 64% | 33 to 55% | 8 to 19% |
| | with rule 9 | 54 to 72% | 67 to 79% | 46 to 65% | 33 to 55% | 8 to 19% |
| 15% | as printed | 95 to 98% | 94 to 97% | 95 to 98% | 92 to 98% | 71 to 89% |
| | as the search stood | 82 to 88% | 81 to 88% | 63 to 72% | 70 to 81% | 67 to 82% |
| | with rule 9 | 95 to 98% | 94 to 97% | 92 to 97% | 90 to 97% | 71 to 89% |
| 20% | as printed | 99 to 100% | 96 to 97% | 99 to 100% | 97 to 100% | 93 to 98% |
| | as the search stood | 34 to 45% | 28 to 38% | 33 to 45% | 35 to 47% | 74 to 84% |
| | with rule 9 | 99 to 100% | 96 to 97% | 99 to 100% | 97 to 100% | 93 to 98% |
| 30% | as the search stood | 7 to 15% | 5 to 7% | 11 to 21% | 10 to 19% | 83 to 91% |
| | with rule 9 | 100% | 95 to 98% | 99 to 100% | 98 to 100% | 94 to 98% |
| 40% | as the search stood | 6 to 12% | 2 to 3% | 6 to 10% | 1 to 4% | 82 to 89% |
| | with rule 9 | 100% | 97 to 99% | 96 to 99% | 97 to 100% | 94 to 98% |
| 50% | as the search stood | 5 to 11% | 1 to 2% | 5 to 9% | 0 to 1% | 75 to 83% |
| | with rule 9 | 100% | 98 to 100% | 91 to 96% | 94 to 99% | 93 to 97% |

Kepler field.

| Light hidden | Count | 0.90 µm | 0.98 µm | 1.20 µm | 1.30 µm | 1.45 µm |
|---|---|---|---|---|---|---|
| 10% | as printed | 42% | 55% | 51% | 50% | 21% |
| | as the search stood | 41% | 54% | 47% | 47% | 20% |
| | with rule 9 | 42% | 55% | 48% | 49% | 21% |
| 15% | as printed | 81% | 89% | 95% | 95% | 82% |
| | as the search stood | 67% | 70% | 47% | 50% | 59% |
| | with rule 9 | 81% | 89% | 91% | 92% | 82% |
| 20% | as printed | 95% | 96% | 99% | 99% | 96% |
| | as the search stood | 50% | 40% | 22% | 21% | 54% |
| | with rule 9 | 95% | 96% | 97% | 96% | 95% |
| 30% | as the search stood | 26% | 18% | 11% | 8% | 69% |
| | with rule 9 | 99% | 97% | 95% | 95% | 96% |
| 40% | as the search stood | 21% | 12% | 8% | 2% | 68% |
| | with rule 9 | 99% | 97% | 91% | 91% | 94% |
| 50% | as the search stood | 18% | 10% | 6% | 1% | 57% |
| | with rule 9 | 99% | 97% | 84% | 84% | 93% |

Hot stars, 3,329 of all seven patches pooled.

| Light hidden | Count | 0.86 µm | 0.90 µm | 0.98 µm | 1.20 µm | 1.45 µm |
|---|---|---|---|---|---|---|
| 10% | as printed | 32% | 34% | 55% | 63% | 27% |
| | as the search stood | 28% | 26% | 55% | 62% | 26% |
| | with rule 9 | 32% | 34% | 55% | 63% | 27% |
| 15% | as printed | 87% | 84% | 93% | 96% | 71% |
| | as the search stood | 63% | 40% | 79% | 74% | 64% |
| | with rule 9 | 87% | 84% | 93% | 95% | 71% |
| 20% | as printed | 98% | 99% | 95% | 99% | 90% |
| | as the search stood | 58% | 24% | 28% | 36% | 61% |
| | with rule 9 | 98% | 99% | 95% | 99% | 90% |

In words: for cliffs of 10% and less nothing changes. The search as it stood was at its best near 15% and
lost the deeper cliffs: 20% in more than half of the stars, 30 to 50% in more than four fifths, except near
1.45 micrometres. With rule 9 the printed numbers hold again to within a few points, and the deepest cliffs
are found. The few points lost near 1.2 and 1.3 micrometres are the price of the higher bar of the stars let
in (6.8 against 6.1). At 50% in the Kepler field 84% are found there: the scatter is measured in units of the star's
middle brightness, and with half the light gone on one side it stays above 4% in some stars.

### 5.4 The stars the rule had kept out

| | Kepler | north | mid | cap2 | cap3 | cap4 | cap5 | all |
|---|---|---|---|---|---|---|---|---|
| Failed the scatter rule alone | 12,326 | 289 | 208 | 202 | 198 | 307 | 281 | 13,811 |
| Let in by rule 9 | 2,062 | 88 | 44 | 65 | 61 | 76 | 80 | 2,476 |
| Set aside: change between visits | 22 | 4 | 1 | 2 | 3 | 1 | 1 | 34 |
| Set aside: brief change | 9 | 1 | 1 | 2 | 0 | 3 | 3 | 19 |
| Set aside: Gaia's record | 61 | 14 | 8 | 7 | 4 | 12 | 10 | 116 |
| Judged | 1,970 | 69 | 34 | 54 | 54 | 60 | 66 | 2,307 |
| Scores of 4 or more | 14 | 0 | 3 | 4 | 2 | 3 | 3 | 29 |
| Highest score that stands | 6.3 | 4.0 | 4.2 | 4.3 | 4.2 | 4.3 | 4.5 | |
| Above the standing bars | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |

The scatter of the stars let in falls from 4.1 to 3.9% in the Kepler field and from 4.2 to 3.5% in the six
patches (middle star). One score is void (the star's core does not show it).

Bars of the standing search: 5.4, 5.4, 6.1, 6.9. Bars for the stars let in, set by the Kepler field: 5.4, 5.4,
**6.8**, 6.9. No star let in is above them in the six patches, where the highest score is 4.5.

With the 434,176 of the standing search, 436,483 stars are now judged.

### 5.5 The stars that hold the new bar: red dwarfs

The two entries above the standing bar are one object: Gaia DR3 2105762202546340992 and 2105762202548465280,
two red dwarfs 0.7 arcseconds apart, which SPHEREx sees as one dot (*Known*, Gaia: G 15.96 and 16.03,
parallaxes 18.5 and 18.9 mas or about 175 light years, colours BP-RP 3.34 and 3.33). The search lists a close
pair twice. Score 6.3 at 1.24 micrometres: a step of 16.5%, where the middle of its colour group has 1.3%.
The third highest, Gaia DR3 2131474625559766400 (colour 3.18; 14.4% at 1.20 micrometres, score 5.7), is as
red.

Reading: red dwarfs have a step of their own near 1.2 micrometres. That reading can fail. If it holds, the
step grows with redness in all red stars, and these three lie inside the range of stars as red as they are.
48,518 stars of all patches redder than BP-RP 1.6 with a fit at 1.22 micrometres (70 images, 6 to 90 mJy,
scatter up to 8%):

| Colour BP-RP | Stars | Step at 1.22 µm, middle | Spread | Share with scatter above 4% |
|---|---|---|---|---|
| 1.6 to 2.0 | 29,632 | +1.0% | 1.9% | 7% |
| 2.0 to 2.4 | 11,978 | +1.7% | 1.9% | 5% |
| 2.4 to 2.7 | 4,631 | +3.6% | 2.3% | 5% |
| 2.7 to 2.9 | 1,330 | +4.8% | 2.5% | 10% |
| 2.9 to 3.1 | 570 | +5.8% | 3.2% | 22% |
| 3.1 to 3.3 | 205 | +7.2% | 3.4% | 48% |
| 3.3 to 3.5 | 78 | +7.5% | 5.6% | 64% |
| 3.5 to 3.8 | 54 | +5.6% | 6.3% | 67% |
| above 3.8 | 39 | +3.0% | 4.5% | 67% |

The step grows from 1% to 7.5% up to colour 3.5. The reddest of the 20 colour groups runs from colour 1.79 to
4.57 in the Kepler field, so its middle is far bluer than these three stars, and their step stands out
against it.

Against stars within 0.15 of their own colour:

| Star | Step at 1.22 µm | Stars as red | Their middle | Their spread | Spreads above the middle | As red and at or above it |
|---|---|---|---|---|---|---|
| 2105762202546340992 | 14.3 ± 2.2% | 166 | 7.4% | 4.3% | 1.6 | 4% |
| 2105762202548465280 | 15.2 ± 2.2% | 169 | 7.3% | 4.2% | 1.9 | 2% |
| 2131474625559766400 | 13.9 ± 1.9% | 355 | 6.9% | 3.6% | 1.9 | 2% |

All three are at the upper end of what stars of their colour show, and inside it. **Explained: the red
dwarfs' own step, judged in a group that is mostly bluer.** Not done: no spectrum from another telescope was
looked at, so why these three have a deeper step than most stars of their colour is not known (*Guess*: metal
content, or two unequal stars in one dot).

The same table shows why the scatter rule kept so many red dwarfs out. Their spectra have bands that a smooth
curve cannot follow, and from colour 3.1 on half of them and more fail the rule. About 60% of the stars let in
in the six patches are redder than 2.7 (246 of 414).

### 5.6 The stars that stay out

11,335 stars fail the rule even around their best curve: 10,264 in the Kepler field, 1,071 in the six patches.

- **Six patches.** 809 of the 1,071 (76%) ranged over 0.05 magnitudes or more in Gaia's own record: variable
  stars. 127 (12%) changed between two SPHEREx visits by the standing rule. 204 (19%) are neither listed by
  Gaia as variable, nor changed between visits, nor redder than 2.7.
- **Kepler field.** 710 (7%) ranged over 0.05 magnitudes in Gaia's record, 245 (2%) changed between visits,
  and 8,930 (87%) carry none of the marks. They are fainter than the judged stars (11.8 against 18.8 mJy at
  the middle star; 38% are fainter than 10 mJy, against 18%) and have more light in the ring around the
  measuring box (7x7 over 5x5: 1.131 against 1.046). So: faint stars with neighbours, in the most crowded of
  the seven patches (*Worked out* from these two numbers; not looked at star by star). Most are just over
  the limit: 6,045 have a scatter between 4 and 5%.

A star with a cliff and one of these troubles stays out, and has not been searched.

### 5.7 An edge shaped like a silicon sheet

Test 02 said that an edge with the shape of an ordinary silicon wafer (0.2 mm) is found in 54% of stars when
it hides 30% of the light and in 84% at 40%. Those fakes skipped the scatter rule too. A quick count on 1,000
judged stars each of the Kepler field and of `mid` (scratch script; scatter only, no scoring):

| Light hidden where the sheet is opaque | 10% | 15% | 20% | 30% | 40% | 50% |
|---|---|---|---|---|---|---|
| Thrown out by the rule as it stood, Kepler field | 1% | 2% | 4% | 24% | 61% | 80% |
| Thrown out by the rule as it stood, `mid` | 0% | 0% | 2% | 28% | 82% | 96% |
| Still out with rule 9, Kepler field | 0% | 0% | 1% | 2% | 5% | 11% |
| Still out with rule 9, `mid` | 0% | 0% | 0% | 0% | 7% | 17% |

So the 84% at 40% was too high as well: most such stars would have been thrown out. With rule 9 nearly all
are let in, because a sharp cliff near 1.0 micrometre follows a silicon edge well enough to bring the scatter
down. Whether they then clear a bar was not counted here. A sheet ten times thinner (0.02 mm) never trips the
rule, and was never found at any depth (test 02).

## 6. What it rules out, and what it cannot

- With rule 9, in 436,483 stars: no steady sharp cliff. One hiding 15% of the light would have been found in
  90 to 98% of the stars of the six patches at cutoffs from 0.90 to 1.30 micrometres, one hiding 20 to 50% in
  91 to 100%, one hiding 10% in 33 to 79%. In the Kepler field: 15% in 81 to 92%, 20 to 40% in 91 to 99%, 50%
  in 84 to 99%. Near 1.45 micrometres: 15% in 71 to 89%, 20 to 50% in 93 to 98% (5.3).
- The statement of tests 02 to 07 that a cliff hiding 20% would have been found in 93 to 100% of stars was
  not true of the search as it stood. It is true of the search with rule 9.
- Not covered: the 11,335 stars that stay out (5.6). Edges that are gradual, like silicon's: rule 9 lets
  nearly all such stars in (5.7), but no fake slope has gone through the scoring with every rule applied, so
  the share found is not known. Cliffs hiding more than half of the light. The gap from 1.04 to 1.15 micrometres and the ends of the spectrum, as before.
- What the fake cliffs still skip: the brightness limits (a faked star is dimmer than the real star it was
  made from; the limits apply to the brightness we see, so they were left as they are); Gaia's colour, which a
  real swarm with a cutoff inside Gaia's red band would shift a little, moving the star to a neighbouring
  colour group; Gaia's record of variability.

## 7. Open points

- A trend with colour for the reddest stars, as test 05 made one for hot stars. It would judge red dwarfs
  against stars as red as they are, and lower the bar of the stars let in.
- Fake edges with a gradual shape through every rule, rule 9 included.
- The 8,930 stars of the Kepler field that stay out without a mark.
- For every later rule: a fake must go through everything a real star goes through, from the first selection
  on. A search inside the gap (plan, point 3) must be tested that way from the start.

## 8. How to reproduce

    cd cutoff
    ./run_search7.sh          # about 7 minutes; needs what run_search6.sh made
    for n in kepler north mid cap2 cap3 cap4 cap5; do
      FAKE_DEPTHS=0.3,0.4,0.5 FAKE_STARS=1000 FAKE_TAG=_deep ../flarestack/.venv/bin/python -I extra/fake_cliffs7.py $n > fake_cliffs7_deep_$n.txt
    done

Printouts: `cutoff/search7.txt` (`search7_all.txt` has the standing search before it), `search7_scan.txt`,
`fake_cliffs7_<patch>.txt`, `fake_cliffs7_hot.txt`, `fake_cliffs7_deep_<patch>.txt`,
`out_patch_<name>/search7.csv` (every star let in, with both scatters and its score).

## 9. Corrections and changes

- **20 Nov.** This test corrects tests 02 to 05 and 07: their shares for cliffs hiding 15% and 20% were too
  high (5.3). Each of those notes now carries a line that says so.
- **20 Nov.** The first run of `search7.py judge` wrote three lists of the standing search again
  (`search4_brief.csv`, `search4_changes.csv`, `search5_variable.csv`) with the stars let in among them. Seen
  in `git status` before anything was committed. `search7.py` now writes the standing lists back at its end;
  the files are as they were.
- **20 Nov, journal entry of 01:34.** "What is left on the plan needs the Mac on power" was wrong for work of
  this kind: it runs from the stored measurements in minutes.

## 10. Sources

- As tests 04 and 05: SPHEREx images at IRSA, Gaia DR3.
