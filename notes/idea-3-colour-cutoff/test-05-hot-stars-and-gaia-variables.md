# Test 05: hot stars by Gaia's class and gravity, stars that Gaia saw change; seven patches judged a third time

| | |
|---|---|
| Idea | 3, colour cutoff |
| Status | done. Two stars came out above a bar; both are explained by the second look |
| Dates | 19 to 20 November 2026 (23:50 to 00:30) |
| Data | No new images: the 38,667 images and 89.1 million measurements of test 04. New from the Gaia archive, per patch: the stars that Gaia's module for hot stars classes O, B or A (12,339 in all) and Gaia's summary of variable stars (42,717 in all) |
| Cost | expected: minutes of archive queries, 5 minutes of judging. Real: 14 queries in 9 minutes; judging and fake cliffs 4.5 minutes; no money. The Mac was on battery |
| Tool | `cutoff/extra/gaia_extra.py`, `extra/search5.py`, `extra/fake_cliffs5.py`, `run_search5.sh`; second look: `extra/look5.py` |
| Result in one line | 434,176 stars judged, no cliff. With hot stars known by Gaia's class and judged against a trend with temperature and gravity, the bar near 0.9 micrometres falls from 9.1 to 5.4, and a cliff hiding 15% of a hot star's light at 0.86 micrometres would now be found in 87% of them (0% before). Two stars are above the new bars; in both the cliff comes from the fit and is not in the images next to the cutoff. **Corrected on 20 November ([test 08](test-08-the-scatter-rule-and-deep-cliffs.md)): the shares for cliffs hiding 15% and 20% were too high for the search as it stood; a rule threw such stars out before they were judged.** |

## 1. Question

[Test 04](test-04-three-rules-seven-patches.md) ended with three things the search did not use: it knew hot
stars by colour and not by Gaia's class, so hot stars behind dust held the bar near 0.9 micrometres at 9.1; it
did not judge hot stars by gravity, although their step near 0.86 micrometres follows gravity; and it did not
use Gaia's own record of which stars vary. With those three in, do the bars fall, does anything rise above
them, and what would the search find now?

## 2. What each reading predicts

As in [test 01](test-01-spherex-pilot-45-stars.md), section 2. Two consequences are used in the second look
(5.4): a cliff that belongs to the star holds in every visit, and it shows in the images on either side of
the cutoff as a jump of about its own size against the star's smooth curve.

## 3. Data

The seven patches of test 04. From the Gaia archive (*Known*), for the same circles and the same range of red
magnitudes as the star lists:

| | Kepler | north | mid | cap2 | cap3 | cap4 | cap5 | all |
|---|---|---|---|---|---|---|---|---|
| Classed O, B or A by Gaia's module for hot stars | 9,137 | 525 | 510 | 458 | 483 | 622 | 604 | 12,339 |
| In Gaia's summary of variable stars | 19,328 | 4,246 | 3,207 | 5,336 | 2,378 | 5,525 | 2,697 | 42,717 |

## 4. Method

`search5.py` is `search4.py` with three more rules. They were fixed before any new score was looked at; the
only numbers looked at first were counts of stars.

4. **Hot stars by Gaia's class.** A star is judged with the hot stars if its colour BP−RP is below 0.25, as
   before, or if Gaia's module for hot stars (ESP-HS) classes it O, B or A.
5. **Hot stars by temperature and gravity.** For hot stars with a temperature and a gravity from that module,
   the depth expected at each trial cutoff is a fitted trend: a + b t + c t² + d g, with t the temperature in
   thousands of kelvin from 9,500 K and g the logarithm of gravity from 3.8. It is fitted over the hot stars
   of all patches, three rounds, leaving out stars more than 3.5 robust spreads off. Temperature and gravity
   are held inside the range that 98% of the fitted stars cover (7,514 to 17,040 K; log g 3.15 to 4.40). The
   spread that belongs to the stars is that of the residuals. A hot star without the two numbers is judged
   against the plain middle and spread of the hot group, as in test 04.
6. **Stars that Gaia saw change.** A star that Gaia lists as variable and whose G brightness ranged over 0.05
   magnitudes (5%) or more in Gaia's own record is set aside and listed. Gaia lists 5.8% of the stars judged
   in test 04 as variable (25,290), most of them by a percent or less, which cannot make a cliff of the size
   the bars ask for; so the flag alone is not used. The 5% is a choice.

Everything else is as in test 04: the scan of 75 trial cutoffs, 1.04 to 1.15 micrometres left out, the rules
against changes between visits and brief changes, 20 colour groups per patch for the other stars, and bars set
by the Kepler field (its highest score per zone plus half a point, at least 5).

`fake_cliffs5.py` is the fake-cliff test with the same scoring: 3,000 stars per patch, and for the hot stars
at most 1,500 per patch (3,329 in all).

## 5. Results

### 5.1 Counts

| | Kepler | north | mid | cap2 | cap3 | cap4 | cap5 | all |
|---|---|---|---|---|---|---|---|---|
| Set aside: changed between visits | 333 | 30 | 33 | 31 | 20 | 37 | 40 | 524 |
| Set aside: a brief change alone | 150 | 38 | 25 | 33 | 38 | 41 | 45 | 370 |
| Set aside: changed by 5% or more in Gaia's record (new) | 1,714 | 417 | 319 | 548 | 213 | 483 | 313 | 4,007 |
| Judged | 162,385 | 44,928 | 37,231 | 42,569 | 42,467 | 52,778 | 51,818 | **434,176** |
| of them hot, by colour | 494 | 76 | 60 | 68 | 75 | 90 | 75 | 938 |
| of them hot, by Gaia's class alone (new) | 3,627 | 207 | 216 | 189 | 220 | 273 | 280 | 5,012 |

Test 04 judged 438,183. The 4,007 stars set aside for Gaia's record: 1,476 spotted pairs of the RS Canum
Venaticorum kind, 1,018 spotted single stars ("solar-like"), 574 pulsating stars of the Delta Scuti and Gamma
Doradus kinds, 383 eclipsing pairs, 223 long-period variables, 291 without a class, 42 others. Their G range:
0.086 magnitudes in the middle. Lists: `out_patch_<name>/search5_variable.csv`.

The stars that are hot by class alone have colours of 0.5 to 0.8 in the middle and up to 2.6: hot stars behind
dust, and stars near 7,500 K, which are redder than 0.25 without any dust.

### 5.2 The hot stars and their trend

5,950 hot stars; 2,973 have a temperature and a gravity. The trend could be fitted at all 75 cutoffs.

| Cutoff | Plain middle | Plain spread | Trend at 9,500 K, log g 3.8 | per 1000 K | per unit of log g | Spread left |
|---|---|---|---|---|---|---|
| 0.84 µm | −1.5% | 0.9% | +0.2% | +0.39 | −2.57 | 0.5% |
| 0.86 µm | +1.3% | 1.5% | +4.4% | +0.76 | −3.70 | 0.6% |
| 0.88 µm | +2.7% | 1.7% | +5.8% | +0.69 | −2.77 | 0.5% |
| 0.90 µm | +2.5% | 1.8% | +4.9% | +0.45 | −1.43 | 0.7% |
| 0.95 µm | +0.4% | 0.3% | −0.6% | −0.34 | +1.86 | 0.5% |
| 1.00 µm | −0.9% | 1.6% | −3.3% | −0.48 | +2.22 | 0.9% |
| 1.20 µm | −1.0% | 0.6% | −1.2% | −0.03 | −0.76 | 0.2% |
| 1.30 µm | +2.4% | 1.5% | +4.0% | +0.19 | −0.92 | 0.5% |
| 1.45 µm | +0.6% | 0.3% | +0.6% | −0.02 | +0.27 | 0.0% |

The step near 0.86 micrometres falls by 3.7% of the light for every unit of log g, as test 04 found from fewer
stars (3.6). With the trend taken off, the hot stars agree with each other to 0.5 to 0.9%, against 1.5 to 1.8%
before. That is what makes a cliff in a hot star findable (5.5).

### 5.3 Highest scores and bars

Highest score in each zone of cutoffs (0.82 to 0.92, 0.92 to 1.04, 1.15 to 1.35, 1.35 to 1.57 micrometres),
test 04 and now:

| Patch | test 04 | now |
|---|---|---|
| Kepler | 8.6, 5.1, 5.9, 6.5 | 4.9, 5.6, 5.6, 6.4 |
| north | 4.8, 4.4, 6.1, 5.4 | 4.8, 4.5, 6.1, 5.3 |
| mid | 5.4, 4.1, 5.4, 5.4 | 4.1, 4.1, 5.4, 5.3 |
| cap2 | 5.9, 4.2, 5.3, 5.3 | 5.1, 4.2, 5.3, 5.4 |
| cap3 | 4.7, 4.6, 5.0, 5.4 | 4.7, 4.6, 5.0, 5.4 |
| cap4 | 6.1, 4.9, 5.1, 5.2 | 6.1, 4.9, 5.1, 5.2 |
| cap5 | 5.1, 4.7, 5.0, 5.5 | 5.1, 4.7, 5.1, 5.5 |

Bars: 9.1, 5.6, 6.4, 7.0 in test 04; **5.4, 6.1, 6.1, 6.9** now.

- First zone: the hot stars behind dust that held 8.6 are judged with the hot stars now. The bar falls from
  9.1 to 5.4.
- Second zone: the bar rises from 5.6 to 6.1. The star that holds it is a hot star (Gaia DR3
  2097202195288092416, class A, 9,437 K, log g 4.1). Its depth of 11.6 ± 1.4% at 0.92 micrometres stands
  further out against the trend, which leaves less spread, than against the plain hot group (5.6, before 5.1).
- Third zone: the eclipsing pair that held the bar in test 04 (Gaia DR3 2086448353089047808, G range 0.55
  magnitudes in Gaia's record) is set aside by rule 6. The bar falls from 6.4 to 6.1.

The stars that hold the Kepler bars now: Gaia DR3 2078037565879188864 (4.9 at 0.88 µm), 2097202195288092416
(5.6 at 0.92), 2102374435424496512 (5.6 at 1.30) and 2080277241006333568 (6.4 at 1.49, the red star of test
04).

### 5.4 Two stars above the bars, and their second look

Neither star's score changed: each was the highest of its patch in test 04 already (6.1), under bars that were
higher then. The bars moved.

**Star G: Gaia DR3 3929660643641204096, patch north.** Red magnitude 11.60, a star like the Sun by Gaia
(5,571 K, log g 4.4), 61.5 mJy, 81 images. Score 6.1 at 1.33 micrometres: a cliff of 9.7 ± 1.3% where stars
of its colour have 0.8%. The bar there is 6.1 (it was 6.4).

- *The images next to the cutoff.* Within 0.08 micrometres there are 4 images on the bluer side and 4 on the
  redder side. Against the star's smooth curve the redder ones are 1.4 ± 0.8% brighter than the bluer ones
  (1.6 ± 0.6% within 0.15 micrometres, 7 images a side). A cliff of 9.7% would show as a jump of most of that
  size.
- *Visit by visit.* The first visit alone (31 May to 7 July 2025) gives 12.9 ± 1.5%; all images without that
  visit give 3.3 ± 1.6%. The second of its three visits has no images in the redder detector.
- *Beyond the cutoff.* From 1.39 micrometres on the star is back on its smooth curve (−0.5, +0.2, −0.5, +1.6,
  +0.7, −0.1%). A cliff leaves everything redder than itself raised.
- *The star.* Not listed as variable, a good single-star solution (RUWE 1.01), nearest Gaia neighbour 31 arc
  seconds away and 3.6 magnitudes fainter.

Only 14 of its images are redder than the cutoff. The cliff is made by the fit, which has a free curve, a free
step at the join and a free cliff, from too few images. **Explained: the fit, not the star.**

**Star H: Gaia DR3 1234624564399686528, patch cap4.** Red magnitude 11.57, 5,963 K, log g 4.0, 59.9 mJy, 96
images. Score 6.1 at 0.84 micrometres: a cliff of 3.6 ± 0.9% where stars of its colour have −2.1%. The bar
there is 5.4 (it was 9.1).

- *The images next to the cutoff.* 7 bluer and 13 redder within 0.08 micrometres: the redder ones are 0.3 ±
  0.4% brighter. No jump.
- *Visit by visit.* The visit with the most images (23 June to 6 August 2026, 47 images) alone gives 1.9 ± 1.2%;
  all images without it give 7.0 ± 1.4%.
- *Where the cutoff sits.* 0.09 micrometres from the blue end of the spectrum. Only 7 of the star's images are
  bluer than it, and there the fit's curve is held by little.
- *The star.* Gaia lists it as a spectroscopic pair of stars (non-single-star flag 2), with radial velocities
  spread over 37 km/s (*Known*). Two stars in one dot have a spectrum that single stars of the same colour do
  not have, so the −2.1% of its colour group is the wrong expectation for it. Nearest Gaia neighbour 25 arc
  seconds away, 4.4 magnitudes fainter.

**Explained: a pair of stars judged as one, and a fit at the end of the spectrum.**

A remark on the bars. They are a trigger for a second look, set by the highest score among the 162,385 stars
of the Kepler field. The six other patches hold 271,791 stars. If scores had the same spread everywhere, the
highest of the larger group would beat the highest of the smaller one in 63 cases out of 100 in each zone;
the half point on top of the bar lowers that. A star or two just above a bar is what chance gives.

### 5.5 What would have been found

Sharp fake cliffs, share of stars in which they are found, bars as in the search (the higher of the patch's
own and the Kepler field's). In brackets: test 04.

Kepler field:

| Hidden | 0.90 µm | 0.98 µm | 1.20 µm | 1.30 µm | 1.45 µm |
|---|---|---|---|---|---|
| 8% | 23% (1) | 19% (25) | 19% (13) | 16% (12) | 4% (4) |
| 10% | 42% (7) | 42% (50) | 51% (43) | 50% (43) | 21% (20) |
| 15% | 81% (37) | 85% (89) | 95% (94) | 95% (93) | 82% (81) |
| 20% | 95% (68) | 97% (98) | 100% (100) | 99% (99) | 97% (97) |

The six patches away from the Milky Way, lowest to highest:

| Hidden | 0.90 µm | 0.98 µm | 1.20 µm | 1.30 µm | 1.45 µm |
|---|---|---|---|---|---|
| 8% | 23 to 43% (1 to 3) | 24 to 36% (33 to 46) | 8 to 27% (9 to 20) | 3 to 18% (3 to 11) | 1 to 2% (1 to 2) |
| 10% | 54 to 72% (8 to 17) | 54 to 68% (62 to 76) | 34 to 65% (35 to 58) | 20 to 55% (21 to 45) | 8 to 19% (6 to 19) |
| 15% | 95 to 98% (56 to 73) | 94 to 98% (96 to 98) | 93 to 99% (92 to 97) | 89 to 98% (89 to 97) | 72 to 89% (69 to 88) |
| 20% | 99 to 100% (90 to 96) | 99 to 100% | 99 to 100% | 98 to 100% | 95 to 99% (94 to 99) |

Hot stars (3,329; test 04 had 973, by colour alone):

| Hidden | 0.86 µm | 0.90 µm | 0.98 µm | 1.20 µm | 1.45 µm |
|---|---|---|---|---|---|
| 8% | 13% (0) | 17% (0) | 6% (6) | 31% (12) | 9% (1) |
| 10% | 32% (0) | 34% (1) | 33% (25) | 62% (38) | 27% (4) |
| 15% | 87% (0) | 84% (49) | 93% (93) | 96% (90) | 72% (39) |
| 20% | 98% (18) | 99% (94) | 99% (100) | 100% (100) | 91% (78) |

- Near 0.9 micrometres the search is far more sensitive: a cliff hiding 10% is found in 42 to 72% of stars,
  against 7 to 17% in test 04.
- Near 0.98 micrometres it is somewhat less sensitive, because the bar of that zone rose (5.3).
- In hot stars a cliff at 0.86 micrometres was hidden below 20% in test 04 ("not settled"). Now 15% is found in
  87% of them and 10% in a third.
- The rule against brief changes set aside at most 0.9% of the fakes, as in test 04.

## 6. What it rules out, and what it cannot

- In 434,176 stars of seven patches there is no steady sharp cliff of the sizes in 5.5, at the cutoffs the
  search covers.
- Still blind from 1.04 to 1.15 micrometres, where silicon's cutoff sits, and weak for edges as gradual as
  silicon's (test 02).
- A star with few images near a trial cutoff can get a cliff from the fit alone (star G: 14 images on one
  side; star H: 7). The search asks for 6 images within 0.15 micrometres on each side; that is too few to be
  safe.
- Stars set aside are not judged: 524 + 370 + 4,007.

## 7. Open points

- The second-look checks of 5.4 (the images next to the cutoff, visit by visit) could be made rules of the
  search itself. Then the bar would no longer hang on the fit's weakest cases.
- The stars that changed between two visits in one detector alone (72 and 11) are looked at one by one in the
  next test.
- Close doubles within the measuring box are still judged twice.

## 8. How to reproduce

    cd cutoff
    ./run_search5.sh                                   # Gaia tables, judging, fake cliffs: about 15 minutes the first time
    ../flarestack/.venv/bin/python -I extra/look5.py north 3929660643641204096 1.33
    ../flarestack/.venv/bin/python -I extra/look5.py cap4 1234624564399686528 0.84

Printouts in the repository: `cutoff/search5.txt`, `fake_cliffs5_<patch>.txt`, `fake_cliffs5_hot.txt`,
`out_patch_<name>/search5.csv` (the 2,000 highest) and `search5_variable.csv`.

## 9. Corrections and changes

- **20 Nov, [test 08](test-08-the-scatter-rule-and-deep-cliffs.md).** The shares given in this note for cliffs hiding 15% and 20% of the light were too
  high. A faked star was never put through the rule "scatter up to 4%", which is measured around a curve
  without a cliff, and a star with a deep cliff fails it. The numbers were not worked out again for the
  search of this test. For the search as it stood in test 07: 15% hidden was found in 63 to 88% of the stars
  of the six patches from 0.90 to 1.30 micrometres (printed there: 92 to 98%) and 20% in 28 to 47% (printed:
  96 to 100%); in the Kepler field 47 to 70% and 21 to 50%. For 10% and less nothing changes. With rule 9 of
  test 08 the printed numbers hold again to within a few points. In hot stars at 0.86 micrometres, 15% hidden was
  found in 63% as the search stood, where this note says 87%; with rule 9 it is 87%.
- **20 Nov.** Test 04 said the bar near 0.9 micrometres "would fall to 6.8 or less" with a rule for hot stars
  by class. It fell to 5.4.
- **20 Nov.** Test 04's page text called a cliff in hot stars near 0.86 micrometres "not settled" below 20%.
  With the trend it is found at 15% in 87% of them.

## 10. Sources

- [Gaia archive](https://gea.esac.esa.int/archive/): tables `gaia_source`, `astrophysical_parameters` (the
  module for hot stars: `spectraltype_esphs`, `teff_esphs`, `logg_esphs`), `vari_summary`,
  `vari_classifier_result`.
- [SPHEREx data archive](https://irsa.ipac.caltech.edu/Missions/spherex.html): the images, as in tests 02 to 04.
