# Test 07: the checks of the second look as rules of the search

| | |
|---|---|
| Idea | 3, colour cutoff |
| Status | done. One star stays above a bar (star H, explained by hand in test 05) |
| Dates | 20 November 2026 (01:12 to 01:33) |
| Data | As tests 04 to 06; nothing new was read |
| Cost | expected: minutes. Real: three runs of search and fake cliffs, 6 minutes each; no money. The Mac was on battery |
| Tool | `cutoff/extra/search6.py`, `extra/fake_cliffs6.py`, `run_search6.sh` |
| Result in one line | A score of 4 or more now has to show in the images on either side of its cutoff and in the star's own core. Of 690 such stars, 28 scores are void, star G among them. The bars are 5.4, 5.4, 6.1 and 6.9. No new star rises above them. The rule needed three attempts, because the fake cliffs showed twice that it threw out real cliffs. **Corrected on 20 November ([test 08](test-08-the-scatter-rule-and-deep-cliffs.md)): the shares for cliffs hiding 15% and 20% were too high for the search as it stood; a rule threw such stars out before they were judged.** |

## 1. Question

In test 05 two stars stood above the bars with cliffs that the fit had made from too few images, and a look by
hand cleared them. In test 06 crowded stars changed in the outer part of the measuring box while their core
held still. Can both checks be rules of the search, without losing real cliffs?

## 2. What each reading predicts

A cliff that belongs to the star shows as a jump in the images on either side of the cutoff, against the
star's smooth curve fitted without a cliff, and it shows in the 3-pixel box as it does in the 5-pixel box. A
cliff made by the fit from few images shows in neither.

## 3. Data

The measurements and scores of test 05 (`search5.py`).

## 4. Method

The checks apply to a star's highest score in a zone of cutoffs, if it is 4 or more (690 stars; the bars are
at least 5). C is the cliff the fit gave at that cutoff.

7. **The images next to the cutoff.** All of the star's images within 0.10 micrometres on either side; J is
   the middle of the redder ones minus the middle of the bluer ones, against the smooth curve without a cliff,
   and eJ its uncertainty. Fewer than 4 images on a side: void. J + 2 eJ below half of C: void. Only where the
   cutoff lies at least 0.15 micrometres from both ends of the star's spectrum.
8. **The star's core.** The same cliff fitted to the 3-pixel box, C3 ± e3. C3 + 2 e3 below half of C: void.

A void score does not count for the bars and cannot put a star above them. `fake_cliffs6.py` puts every fake
cliff through both rules.

## 5. Results

### 5.1 Three forms of rule 7

| Form | What it did | What the fake cliffs showed |
|---|---|---|
| First: only images kept by the smooth fit | 169 scores void | It threw out real cliffs, the deeper the more: 42 to 74% of cliffs hiding 20% at 1.45 micrometres, 10 to 29% at 1.20. A smooth curve without a cliff treats the images next to a real cliff as outliers and drops them, and the rule then finds too few images |
| Second: every image, middles | 56 scores void | Fine away from the ends (at most 0.5% at 1.20 and 1.30). At the blue end it still lost cliffs: 30 to 38% of cliffs hiding 15 to 20% at 0.86 micrometres in hot stars, 4 to 8% at 0.90 in other stars. So close to its end the curve bends to follow a real step, and the images no longer show it |
| Third: as the second, and not within 0.15 micrometres of an end | 28 scores void | At most 4.7% of cliffs hiding 20% at 0.98 micrometres (hot stars; 3.8% in the others), 1.8% at 1.45, under 1% elsewhere |

The second and third forms were written after the scores and bars of the form before had been printed. The
printouts of the first two forms are kept in `cutoff/search6_first_form/` and `search6_second_form/`.

### 5.2 What stands

| | Kepler | north | mid | cap2 | cap3 | cap4 | cap5 | all |
|---|---|---|---|---|---|---|---|---|
| Stars with a score of 4 or more | 241 | 91 | 67 | 54 | 74 | 99 | 64 | 690 |
| Scores void | 7 | 5 | 4 | 2 | 4 | 4 | 2 | 28 |

Of the 28: the images next to the cutoff do not show it 18; too few images 7; the star's core does not show
it 3.

Highest score by zone, test 05 and now (only where it changed): Kepler second zone 5.6 to 4.9; north third zone
6.1 to 5.5 (star G is void: jump 2.6 ± 1.0% against a fitted cliff of 9.7%).

Bars: 5.4, 6.1, 6.1, 6.9 in test 05; **5.4, 5.4, 6.1, 6.9** now.

One star is above the bars: star H (Gaia DR3 1234624564399686528, 6.1 at 0.84 micrometres, bar 5.4). Its cutoff
lies 0.08 micrometres from the blue end of its spectrum, so rule 7 does not apply. The look by hand of test 05
stands: a pair of stars by Gaia, and a fit at the end of the spectrum.

### 5.3 What would have been found

Share of stars in which a sharp fake cliff is found; in brackets test 05.

| Hidden | 0.90 µm | 0.98 µm | 1.20 µm | 1.30 µm | 1.45 µm |
|---|---|---|---|---|---|
| Kepler, 10% | 42% (42) | 55% (42) | 51% (51) | 50% (50) | 21% (21) |
| Kepler, 15% | 81% (81) | 89% (85) | 95% (95) | 95% (95) | 82% (82) |
| Six patches, 8% | 23 to 43% | 38 to 50% (24 to 36) | 15 to 27% (8 to 27) | 7 to 18% (3 to 18) | 1 to 2% |
| Six patches, 10% | 54 to 72% | 67 to 79% (54 to 68) | 47 to 65% (34 to 65) | 33 to 55% (20 to 55) | 8 to 19% |
| Six patches, 15% | 95 to 98% | 94 to 97% (94 to 98) | 95 to 98% (93 to 99) | 92 to 98% (89 to 98) | 71 to 89% (72 to 89) |
| Six patches, 20% | 99 to 100% | 96 to 97% (99 to 100) | 99 to 100% | 97 to 100% (98 to 100) | 93 to 98% (95 to 99) |
| Hot stars, 10% | 32% (at 0.86), 34% | 55% (33) | 63% (62) | | 27% (27) |
| Hot stars, 15% | 87% (at 0.86), 84% | 93% (93) | 96% (96) | | 71% (72) |

Near 0.98 micrometres the search gained, because the bar of that zone fell from 6.1 to 5.4. The price is 3 to
5% of the deepest cliffs there, which the checks make void.

## 6. What it rules out, and what it cannot

- As test 05: no steady sharp cliff of the sizes in 5.3 in 434,176 stars, at the cutoffs the search covers.
- Rule 7 cannot work within 0.15 micrometres of the ends of the spectrum: all cutoffs from 0.82 to 0.90 and
  beyond 1.48 micrometres stay unchecked, and a fit artefact there can still reach a bar.

## 7. Open points

- A check that works at the ends of the spectrum, for example a straight line through the images on the long
  side of the cutoff, carried over to the short side.
- The rest of the plan in the [README](README.md).

## 8. How to reproduce

    cd cutoff
    ./run_search6.sh          # about 6 minutes; needs what run_search5.sh made

Printouts: `cutoff/search6.txt`, `fake_cliffs6_<patch>.txt`, `fake_cliffs6_hot.txt`,
`out_patch_<name>/search6_void.csv`.

## 9. Corrections and changes

- **20 Nov, [test 08](test-08-the-scatter-rule-and-deep-cliffs.md).** The shares given in this note for cliffs hiding 15% and 20% of the light were too
  high. A faked star was never put through the rule "scatter up to 4%", which is measured around a curve
  without a cliff, and a star with a deep cliff fails it. The numbers were not worked out again for the
  search of this test. For the search as it stood in test 07: 15% hidden was found in 63 to 88% of the stars
  of the six patches from 0.90 to 1.30 micrometres (printed there: 92 to 98%) and 20% in 28 to 47% (printed:
  96 to 100%); in the Kepler field 47 to 70% and 21 to 50%. For 10% and less nothing changes. With rule 9 of
  test 08 the printed numbers hold again to within a few points. The table of 5.3 is the count "as printed" of test 08.
- **20 Nov.** Rule 7 was changed twice within half an hour, each time because the fake cliffs showed that real
  cliffs were lost (5.1). Both changes came after scores had been seen. No star's standing depends on which
  form is used, except that stars G and H are void in the first two forms and only G in the third.

## 10. Sources

- As tests 04 and 05.
