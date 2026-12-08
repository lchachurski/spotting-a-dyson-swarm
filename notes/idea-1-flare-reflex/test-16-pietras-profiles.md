# Test 16: the flare profiles of Pietras et al. (2022) in place of Davenport's template

| | |
|---|---|
| Idea | 1, flare reflex: is the excess of TIC 176980970 an ordinary decay under another published flare model? |
| Status | done for TIC 176980970. All stars: the made-up fades are done (thresholds 10.0 and 8.6); the search was stopped on the owner's word on 7 December at 23:48 and is still to run. Reviewed that night (last section) |
| Dates | 7 December 2026, 22:22 to 22:30; all stars 22:32 to 23:48; review 23:47 to 00:05 |
| Data | none new: the saved curves of the final search (`flarestack/out_v3/tess_176980970.npz`) |
| Cost | Said beforehand: about 15 minutes of AI work and seconds of machine time. It took about 25 minutes of AI work and 2 minutes of machine time |
| Tool | `flarestack/extra/pietras_profiles.py`. Printout: [test-16-printout.txt](test-16-printout.txt). Chart for the owner (the two shapes; TIC 176980970 with both): [test-16-chart.png](test-16-chart.png), from `flarestack/extra/pietras_chart.py`. Second chart (the models as published, and what the search makes of them): [test-16-chart-raw.png](test-16-chart-raw.png), from `flarestack/extra/pietras_chart_raw.py` |
| Result in one line | With any of the three average profiles of Pietras et al. the star scores 7.78 to 7.90 (7.67 with Davenport's template), the step stays at 1269 to 1308 ppm and ends at 7.5 h, both pairs of halves agree, and the star stays below the threshold of 9.2. Their model does not explain the excess. The swap could hardly have changed the result, because the search fits the decay time itself (last section) |

## What was asked

The owner, 7 December 2026, after Pietras et al. 2022 was cited: "please use their model as well against our idea",
for all stars if possible, the suspicious one first, and say whether it is worth it before the paper changes.

## How

Pietras, Falewicz, Siarkowski, Bicz and Preś 2022 (ApJ 935, 143; arXiv:2207.11039, read: abstract, method, results,
profiles) fit TESS flares with one or two profiles of Gryciuk et al. 2017, a Gaussian heating function convolved with
an exponential decay, and give three average profiles in units of the full width at half maximum (their Table 2). The
tool normalises each to 1 at its peak and puts it in place of Davenport's template in both places where the search uses
a flare shape: the first term of the fade model (`afterglow.py`) and the made-up fades (`extra/luck_check.py`). A
flare's width is ED / (k A), with k the area under the normalised profile. Everything else is the repaired search with
the star's own random numbers, so the template is the only difference. Davenport's run reproduces the published row
exactly (7.67, 1258 ppm, 7.5 h, level 0.69, halves 4.28/7.22 and 3.99/7.07).

## What came out

The profiles (x = time after the peak in units of the profile's own FWHM):

| Profile | area k | at x = 5 | at x = 10 | e-folding time of the tail |
|---|---|---|---|---|
| Davenport et al. 2014 | 1.80 | 0.076 | 0.019 | 3.59 FWHM |
| Pietras, one profile | 1.27 | 0.0034 | 0.00001 | 0.86 FWHM |
| Pietras, two profiles, one B | 1.36 | 0.011 | 0.00011 | 1.09 FWHM |
| Pietras, two profiles, B1 and B2 | 1.47 | 0.014 | 0.00018 | 1.15 FWHM |

Their average flares fade three to four times faster in the tail than Davenport's, so ten widths after the peak they
keep 100 to 2000 times less light. (Pietras et al. say the difference beyond two widths may come from how the end of
a flare is determined.)

TIC 176980970, long window, 14 flares, repaired search:

| Template | score | step | end | level | small/big halves | early/late halves | made-up fades (2000): median, 99%, highest |
|---|---|---|---|---|---|---|---|
| Davenport | 7.67 | 1258 ppm | 7.5 h | 0.69 | 4.28 / 7.22, agree | 3.99 / 7.07, agree | 2.16, 5.54, 7.61 |
| one profile | 7.90 | 1308 ppm | 7.5 h | 0.72 | 4.18 / 7.45, agree | 4.06 / 7.26, agree | 2.36, 5.75, 7.96 |
| two profiles, one B | 7.78 | 1269 ppm | 7.5 h | 0.70 | 4.29 / 7.28, agree | 3.99 / 7.12, agree | 2.31, 5.73, 7.72 |
| two profiles, B1 and B2 | 7.80 | 1276 ppm | 7.5 h | 0.70 | 4.28 / 7.32, agree | 4.00 / 7.14, agree | 2.33, 5.74, 7.75 |

Made-up fades at least as high as the real score, with all checks passed: 0, 1, 0, 0 of 2000. None reaches 9.2.

With Pietras's profiles the fitted stretch sat at the top of the grid (3.5). With the grid widened to 15 (a check run
from the shell, not kept in the printout) the scores are 7.73 (Davenport), 7.75 (one profile, stretch 5), 7.82 and
7.85, the steps and the end unchanged.

The fade-only fit is almost the same whatever the template (3 to 4 h: 1306 to 1326 ppm; 6 to 7 h: 551 to 566 ppm),
because at hours after a flare the fade model's light comes from its slow tails, which are the same in every run. The
data stay near 1300 to 1600 ppm until 7 h and fall to 85 ppm in the hour from 7 to 8 h and below zero after that; a sum
of decaying profiles, one or two per flare, of either family, cannot do that.

## What it means

*Worked out:* the result for TIC 176980970 does not depend on which of the two published flare models describes its
flares. Their model makes an ordinary decay explain less of the late light, not more. The star remains below the
threshold and within the reach of chance, as before.

*Known:* the made-up fades of this one star are not the measure of chance the paper uses; that is how often some star
in a whole made-up search reaches the score (27% in the paper, `\PobsTess`, with Davenport's template). Only a run
over all stars gives it with Pietras's profiles. (Corrected in the last section: the 27% belongs to the first version
of the search. For the final search the figure is 19.8%, and 21.5% with Pietras's shape.)

## All stars (started on the owner's "sounds good", 7 December 2026, 22:32)

The whole search (TESS 2678 stars, Kepler 2236) with the two-profile shape with B1 and B2, the one of the three that
leaves an ordinary decay the most light late in the tail: made-up fades for every star, the threshold from them, then
the search. `flarestack/out_luck/run_pietras.sh`; the shape is chosen with `FLARESTACK_TEMPLATE=pietras_B1B2`
(`flarestack/profiles.py`); without it `afterglow.py` and `luck_check.py` give the published numbers (checked on five
stars to the last digit). Results in `flarestack/out_luck/pietras_B1B2/` and `stage2_repaired_pietras_B1B2.csv` in
`out_v3` and `out_kepler`. *Guess*: three hours of machine time on ten cores; about 20 minutes of AI work to read the
results and change the paper. Expected (*Guess*): every score shifts by a few tenths and the threshold with it; no star
flagged; limits within a few per cent of the published ones.

## The made-up fades of all stars, and a review of the test (7 December 2026, 23:47, into the night)

The owner asked for the day's work to be reviewed (it had been done by Claude Opus 5.5 by mistake; the review is by
Claude Fable 5.2) and for the run to be stopped until the next day. The run was stopped at 23:48, two minutes into the
search stage; nothing had been written to the tables. The made-up fades of every star had finished at 23:46 (74
minutes on ten cores, on battery) and are kept in `flarestack/out_luck/pietras_B1B2/`.

**Checked and found right.** The ten numbers of Table 2 and the three counts, against the paper's text (ar5iv copy of
arXiv:2207.11039). The closed form of the profile, against a numerical integral of the convolution (ratio 1.000000 at
three times). The three average profiles peak at 0.95 to 1.00 with a full width at half maximum of 0.98 to 1.04 in the
table's own units, so the table is in the units the tool assumes. The journal reference, against Crossref (ApJ 935,
143, 2022). Without the switch the code is the old expression, and no published table, number or figure changed. The
recipe for the threshold in `run_pietras.sh` gives 9.18 and 8.31 on the published made-up fades, as it should.

**The thresholds** (the score that the best passing star of a made-up search reaches in 5% of searches; in brackets
the 68% range from resampling the 400 searches):

| | Davenport's template (published) | Pietras, two profiles, B1 and B2 |
|---|---|---|
| TESS | 9.2 (8.7 to 9.4) | 10.0 (9.4 to 10.5) |
| Kepler | 8.3 (8.1 to 8.4) | 8.6 (8.4 to 8.7) |

*Worked out:* the typical score does not move. The same star with the same random numbers scores 0.01 higher at the
median with Pietras's shape (TESS; 0.02 for Kepler), and 58% of the draws rise. The threshold moves because of a few
stars at the top. Of the 2 million TESS draws, 20 pass all checks at 9.18 or more with Davenport's template and 30
with Pietras's shape; TIC 140859822 goes from 2 to 9 and TIC 230981685 from 3 to 7. Without TIC 140859822 the two
thresholds are 8.9 and 9.2.

*Worked out, and a weakness of the run as it was set up:* the grid of stretch factors (0.5 to 3.5) was made for
Davenport's template. For a flare of the same energy and amplitude the tail of Pietras's shape is about 2.5 times
shorter (e-folding time 0.78 against 1.99 times ED/A), so the fit asks for a stretch about 2.5 times larger and
reaches the top of the grid sooner: where Davenport's template takes 1.5, Pietras's shape takes 3.5, the top (TIC
176980970 and TIC 140859822, both looked at); where it takes 0.75 or 1.0, 2.25. The made-up fades then stretch the
fitted shape by up to 28% more, beyond the grid, where the fit cannot follow, and the light left over is taken for a
step. With Davenport's template the same stars sit inside the grid. So part of the rise of the threshold comes from
the grid and not from the shape. For TIC 176980970 this was checked on the day (grid widened to 15: 7.73 to 7.85).
For all stars it was not.

*Worked out:* what the made-up fades already say about TIC 176980970, whatever the threshold. Some star passes all
checks of the final search with a score at least as high as this star's in 19.8% of the made-up searches with
Davenport's template (score 7.67) and in 21.5% with Pietras's shape (score 7.80). The star's own made-up fades never
do (0 of 400 with either). The reach of chance is the same with either shape.

*Corrected:* the paper's 27% (`\PobsTess`) is for the conditions of the first version of the search. The figure for
the final search is the 19.8% above, and the run with Pietras's shape gives its counterpart, 21.5%, not a counterpart
of the 27%.

*Minor:* the chart's first panel, and the "6 times" and "107 times", compare the two shapes at equal multiples of
their own widths. In the search a flare's width comes from its energy, and Pietras's shape gets a width 1.22 times
larger; at the same clock time the gap is 2.5 times at 5 of Davenport's widths (34 minutes for this star) and 22
times at 10 (68 minutes).

**Still to do; the owner decides which.** (a) Only the search stage with Pietras's shape and the thresholds above:
about one hour on ten cores (*Guess*, from the 45 minutes of the published search and the slower shape). (b) First
the made-up fades again with the stretch grid multiplied by 2.5 for Pietras's shape, so that both shapes cover the
same range of decay times, then the search: two to two and a half hours on ten cores (*Guess*). (b) is the cleaner
test: its threshold would show what the shape does, not what the grid does. Either way about 20 minutes of AI work to
read the results. The paper's sentence in Section 9.3 ("... nor the profiles that Pietras et al. fitted to TESS
flares were tried") is no longer true and waits for the result.

## Why the two models end up on one line (8 December 2026, 00:07, then 09:03 to 09:11)

The owner, on the first chart: "how come these models differ so much on default but applied to our data the chart
lines are almost the same", and whether averaging over the flares does it.

*Worked out:* it is not the averaging. Averaged over the same 14 flares, the two models as published (each flare
with its own height and with its width from its energy; nothing fitted) still differ, and both leave far less light
than is measured from 3 hours on. Light in ppm, each number the mean over the flares that have data in that half
hour (all 14 from 2 hours on):

| Hours after the peak | measured | Davenport as published | Pietras as published | fitted: Davenport's flare | fitted: Pietras's flare | fitted: slow fade | total, Davenport | total, Pietras |
|---|---|---|---|---|---|---|---|---|
| 2.0 to 2.5 | 1949 | 1556 | 128 | 1137 | 1114 | 1194 | 2314 | 2324 |
| 2.5 to 3.0 | 2524 | 875 | 37 | 734 | 700 | 1080 | 1799 | 1795 |
| 3.0 to 3.5 | 899 | 505 | 11 | 486 | 452 | 977 | 1450 | 1442 |
| 4.0 to 4.5 | 1217 | 178 | 1.0 | 225 | 198 | 800 | 1015 | 1009 |
| 5.0 to 5.5 | 1421 | 65 | 0.1 | 109 | 91 | 655 | 756 | 755 |
| 6.0 to 6.5 | 1566 | 25 | 0.0 | 55 | 43 | 536 | 584 | 587 |
| 3 to 7.5, mean | 1370 | 138 | 1.8 | 167 | 148 | 677 | 835 | 834 |

The lines of the first chart were not the published models. They were the search's fade model, which (1) scales the
flare shape (to 0.28 of each flare's height with Davenport's shape, to 0.09 with Pietras's), (2) stretches it in
time (by 1.5 and by 3.5) and (3) adds a slow fade of its own (5 hours, about 1900 ppm at the start, with both).
Beyond its first few widths each model is an exponential fall, and what the models differ in is its rate. The
stretch takes that rate from the data. After the fit the two flare parts agree within 35 ppm from 1.5 hours on, the
slow fade is the same within 42 ppm, and it carries 81% of the fade model's light from 3 to 7.5 hours.

*What it means.* Putting Pietras's profile in place of Davenport's is a weak test by construction: the search
discards the property in which the two models differ. "The result does not depend on the template" is true, and the
reason is the search's own freedom, not agreement between the models. The first chart's title ("both models give
the same ordinary fading") hid that. As published, neither model accounts for the light from 3 to 7.5 hours (138
and 2 ppm against 1370 measured). That alone is not unusual and speaks neither for nor against the idea: nearly
every star of the samples shows extra light for hours after its largest flares (the paper, Section 2.3), which is
why the search tests a plateau against a fitted slow fade and not against a published template.

For the paper, when the owner says so: the sentence on this test should say that the result does not depend on the
template because the search fits the decay time and adds a slow tail, not that a second flare model was tested
against the excess and failed. Done on 8 December 2026 on the owner's word ("apply the fixes you noticed"): Section
9.3, item 2 of the paper gives the star's scores with these profiles and says that it is a weak test and why.

Cost: about 15 minutes of AI work and about 20 seconds of machine time (said beforehand: 10 minutes and seconds).
