# Review of the draft, 28 November 2026

Three reviewers (instances of the same AI system, started on the owner's instruction of 27 November) read the
draft of 10:00: claims and form; method and statistics; stellar astrophysics. Each numerical claim that
changes the paper was checked with our own run (`flarestack/extra/review_checks.py`, printout in
`review_checks.txt`) before the paper was changed. The full reports are in the session record.

## Major findings and what was done

| Finding | Reviewer | Done |
|---|---|---|
| KIC 6219880 is explained by its own flares: the light lasts longer after its bigger flares (3.1 sigma), and with one common end for both halves it fails the energy condition | astrophysics; statistics | Checked, holds. The star is now "explained by vetting". One star is left, not two. Abstract, tables, sections 5 to 9 rewritten |
| The energy and date conditions fit each half with its own end and never compare the ends | statistics | Stated in the method and in the limitations; halves with a common end added to the table of the four stars. The search itself was not rerun |
| The rotation condition rejects ends at whole turns only; with half turns TIC 176980970 would not have been flagged | astrophysics | Stated in the abstract, the method, the table (half the rotation period) and the limitations |
| The end of the excess at half a turn: false steps from the star's own decay end there in 1.5% of cases, so the coincidence speaks against chance and for an origin on the star | astrophysics | The 1.5% was checked and holds. The step from it to "an origin on the star" does not: see "Corrected afterwards" below |
| A modulation at the rotation period locked to the flares was not tested | astrophysics | Tested: it fits worse than a step (16.6 against 8.6; loses by that margin in 34 of 2,000 noise draws) and is not excluded. In section 6.4 |
| Line emission and loops above the surface are missing from the natural explanations; two colours do not settle them | astrophysics | Added to sections 2.4, 6.4 and 7.4 as not tested |
| The score depends on the random seed of its calibration (40 flare-free sets): TIC 176980970 7.3 ± 0.5, flagged in 80% of 60 reruns | statistics | Checked, holds. New paragraph in 5.5, rows in the table, limitation 2. The calibration itself was not rebuilt |
| "About 5%" (each star's own odds times the number of stars) is not valid: 22 TESS stars exceed all their own simulations where 4 are expected | statistics | Checked, holds. The number is withdrawn; 27% of simulated searches is the only search-wide number |
| "Lower bound" for the simulated false-alarm rate is not established | statistics | Reworded to "an estimate good to about a factor of two", with the comparison of real and simulated counts |
| The Kepler limit at 0.05% sits in the window where stars were flagged below that height | statistics | The headline Kepler limit is now 0.1% for 6 hours (under 0.25%); the rule is stated |
| Conclusions and introduction claimed more than the body ("pass every test", "3 sigma", "would settle it") | claims | Rewritten |
| Abstract too long, upper limit without a number, "static" for "passive" | claims | Rewritten, 245 words |
| The limits hold for stars with 12 or more stacked flares, not for flare stars in general | claims; statistics | Stated |
| AI disclosure: "with the assistance of" understates it | claims | Now: produced by an AI system under the author's direction, criticized by three further instances; the author posed the questions, directed the work and takes responsibility |
| "What the two stars would imply" reads as a plausibility argument | claims | Now one star, framed as conditional on the least likely reading, with the sentence that nothing in it explains the end at half a turn |
| Code and data must be public before the paper is posted | claims | Not done: the public copy of the repository is refreshed only on the owner's word. Listed under "Before posting" in `README.md` |

## Done afterwards, on the owner's word ("we should probably rerun this experiment for all the stars")

- The search was run again on all 4,914 stars with the three gaps closed and a threshold set against simulated
  decays (9.2 for TESS, 8.3 for Kepler): `notes/idea-1-flare-reflex/test-13-repaired-search.md`. No star is
  flagged. The paper was restructured around this final search; the first version and its four stars are now
  one section of it.

## Corrected afterwards, on the owner's objection (28 November, 17:10)

The owner: an unnamed "something on the star" cannot be rated above a named idea without a calculation, and a
hot spot "would appear in different places and end at different time". Both points hold. Test 11 had measured
the second on 24 November (flares spread over six hours of the turn; light still there in the flares whose
patch would be gone), and the reviewer's reading was taken over without being set against it.

- New check, `review_checks.py turn` (saved record): light that turns with the star, in four forms, passes for
  the plateau we see in 0.7%, 0%, 1.1% and 0.4% of 4,000 tries; flare by flare, a patch on the spotted side
  looks this wrong in 0.6% of tries. That is no better than chance does on the end of the plateau (1.5%).
- The paper no longer says that the end at half a rotation "points to the star itself" or that an origin on
  the star is the most likely one. It says that the match is unexplained, that the probabilities are for one
  star and do not rank chance against rotation, and that an artificial origin is to be considered only when
  the natural ones are excluded, which they are not (abstract, sections 6.2, 6.4, 6.8, conclusions).
- The result of the search is untouched: no star is flagged.

## Corrected afterwards, on the owner's second objection (28 November, about 19:20)

The owner: the end at half a turn "could be very well a coincidence", and to use it against the idea is
"quite convenient". On the half turn this holds.

- Like for like, a false plateau of this star ends at 7.0 or 7.5 hr in 1.5% of cases and a plateau of
  unrelated length in 12% (2 of the 17 trial ends). The match counts against chance more than against a real
  plateau.
- The rejection of half rotations decides no case in the final search: the two stars it rejects above the
  threshold have 9 and 10 flares, and TIC 176980970 is below the threshold (7.67 against 9.2). It was
  introduced after that star had been inspected. Its cost is now stated: 12% of the trial ends of the long
  window in the TESS sample, and a third or more for stars that rotate in 18 hr or less.
- Changed in the paper: the opening of section 6, the outcome of the final search (section 5), the limits
  (section 7.1) and two sentences of the conclusions. The closing sentence no longer says that such features
  "deserve suspicion before anything else"; it says they must be tested against rotation before they are read
  either way.
- Unchanged: no star is flagged, and a star with this statistic turns up in 27% of simulated searches.

## Argued from the idea's side (28 November, 19:27 to 21:20)

On the owner's instruction a further instance of the AI system argued for the idea, round by round, and each
of its points was checked against the saved records before the paper was changed. The record is
`notes/idea-1-flare-reflex/test-14-argued-from-the-ideas-side.md`; the printout is `advocate_checks.txt`.
What changed in the paper:

- KIC 6219880 is no longer "explained": it is not a plateau of one length, and a hold that lasts longer after
  larger flares is not excluded. Abstract and conclusions say that three stars "behave as decays do".
- The final search could not have flagged a real plateau of TIC 176980970's height with 14 flares, and can
  never flag the star, because it rejects an end at half a rotation. A test on new flares only, with the star
  and the end fixed, is now written into the paper.
- Beside the 27%: 3.5% for a star that is also as far above its own simulated decays, stated as a floor. The
  simulations grant the star equal heights and test only level against fading.
- Equal height is a filter of about ten, not "the sharper test": one comparable star in ten has a slow tail as
  independent of flare energy.
- "A hold timed by the rotation" is in the paper as an artificial reading of the end at half a rotation,
  thought of after the match; it needs a belt.
- The "three weak signs" of a modulation were one sign and a consequence of the baseline.
- The limits are given as ranges over durations, and as shares of stars with a belt.
- Five stars above the threshold got a first look; TIC 404012623 is step-like and has not been vetted further.
- The hourly numbers of TIC 176980970 were not reproducible and were replaced.

Unchanged: no star is flagged; nothing is called a detection.

## Not done, on purpose

- Light curves from simple aperture photometry or another pipeline for TIC 176980970; its centroids; a Gaia
  check of binarity. Listed as not examined.
- Extending the star's stacked curve to 30 hours in the figure (needs the light curves again).
- Five further references that the astrophysics reviewer named; three were verified and added (Ilin and others
  2021; Alvarado-Gómez and others 2018; Maehara and others 2021).

## Minor findings

Applied: counts of earlier candidates, table rows that sum, American spelling, one value for the plateau
height, "ppm" defined, figures cited and relabelled, quality bits stated, missing clauses of the method
(flare cap, class rule, masking of all flares, same-window rule), reference list form.

## Shortened on 28 November 2026 (23:50 to 23:59): what was cut, and where it went

The owner asked whether the paper needs to be so long and whether the abstract needs to sit on its limit. It
does not. The examination of TIC 176980970, a star that no search flags, took 3,780 of 13,080 words, four times
the space of the prediction. The paper went from 21 to 18 pages and from 13,080 to about 9,900 words of main
text; the abstract from 250 to 219 words. No number is new and no conclusion changed. The 21-page version is
the git tag `paper-long-21-pages`.

- **Abstract.** Gone: the four conditions on shape and repeatability, and "We find no evidence for the
  signature" (the sentence stays in the conclusions). The idea is named in the second sentence.
- **Section 6, the case of TIC 176980970** (3,780 to about 1,640 words). The subsections "Instrument and
  processing", "A decay that looks level", "Later flares, and responses at different times" and "Material
  around the star" became Table 5, "Checks on the excess", with one line per check. Left in the text: the
  excess itself, chance (27%, the floor of 3.5%, equal heights granted by the simulations, one comparable star
  in ten, 12 of 1,624 level means), rotation (1.5% and about 0.1; the forms tied to the rotation; the hold
  timed by the rotation) and the summary. Not in the paper any more, still in the notes of tests 11 to 14 and
  in the tag: the comparison of the catalog temperature with the main sequence; the 10% and 6% beside the
  3.5%, and the discussion of the other 12 stars far above their own simulations; the two stars of the 12
  that end at the edge of the range; the fit of all 56 flares with a switch against a smooth growth (88
  against 93); the 24 s of equivalent duration that the excess holds; 11 of 14 flares near minimum light; the
  stacks rebuilt to 30 hours as a second test of the rotating region; the single flares against a region in
  view (13.4 against 18.3); the detailed levels after the plateau; the light echo; 2 of 11 stars with z of 5
  or more that end at half a rotation.
- **Section 5.5, the first version and its four stars.** One or two sentences per star, the numbers in
  Table 4. Gone: the smaller flares of TIC 420113351 and KIC 6290811 measured against the flagged height; for
  KIC 6219880 the rank correlation and the preference for one height that rested on a single flare.
- **Discussion.** Gone: the limits for the smallest and largest heights at 6 hours; the fifth of stars that
  lose a third of their trial ends; the escape speed; the shares of the ring seen during a plateau; the
  projection to 50 flares; the difficulty of two-band photometry from the ground; Webb's measured precision;
  the proton energy of the ejecta; the remark on turning hours in advance.
- **Introduction.** The road map is shorter; the sentence on KIC 8462852 went (the paper is cited where its
  order of checks is used). The footnote on the literature searches is shorter and names 28 November as well.
- **Method.** Section 4.5 in two paragraphs, same content.
- **Layout.** Large tables may share a page with text (five float settings in the preamble); before, the new
  table took a page of its own.
- **Not touched:** the prediction, the data, the method except 4.5, the results up to 5.4, the figures, the
  other tables, the limitations except one repeated clause.

## Read sentence by sentence on 29 November 2026 (00:00 to 00:09)

The owner asked for another way of shortening: not by where the most text is, but by reading every sentence
and marking what is obvious to the reader, what needs less explanation, and what can be said in fewer words.
The reader assumed is a working astronomer. 40 places were found and changed, 475 words in all
(5% of the main text, now about 9,400 words). The paper stays at 18 pages; the last one is a third full. No
number and no conclusion changed.

| Where and why | Words saved |
|---|---|
| intro: two paragraphs of earlier work as one; the story of another search's false alarms is not needed here | 40 |
| intro: a sentence that only announces the next ones | 4 |
| intro: two closing sentences as one | 3 |
| intro: a sentence that only announces the next one | 4 |
| intro: the road map lists what the section headings already say; only the reason for reporting two versions is kept | 50 |
| 2.1: the geometry in two sentences instead of three | 25 |
| 2.1: said in the introduction already | 18 |
| 2.2: the converse of the list just above it | 28 |
| 2.3: two short sentences as one | 0 |
| 2.3: a unit conversion the reader can do | 9 |
| 2.3: a unit conversion the reader can do | 5 |
| 2.4: the converse of the list of signatures | 21 |
| 2.4: every reader knows that flare stars are spotted and rotate | 7 |
| 3.1: not needed for the argument | 12 |
| 3.1: every reader knows what TIC and KIC numbers are | 18 |
| 3.2: every reader knows ppm; it is now spelled out once at first use | 17 |
| 3.3: a sentence that only announces the next two | 6 |
| 4: the headings say which subsection describes which version; the code is named in the data statement | 20 |
| 4.2: said in the introduction already | 9 |
| 4.4: Section 2.4 explains it; here a pointer is enough | 19 |
| 5.1: ppm spelled out once, at its first use | -4 |
| 5.2: a sentence that only describes the figure, merged into the finding | 21 |
| 5.2: follows from the sentence before it | 7 |
| 5.2: a threshold above the highest control is reached by no control | 5 |
| 5.2 figure caption: repeats the text | 19 |
| 5.3: a sentence that only points to a table, merged into the finding | 12 |
| 5.4: the median and the 99th percentile were given two paragraphs earlier | 16 |
| 6.1: every reader knows that the TESS Input Catalog rests on Gaia | 6 |
| 6.4: the summary gave the numbers of the three short subsections above it a second time; now it gives only what they add up to | 23 |
| 7.2: two opening sentences as one | 5 |
| 7.1: the opening sentence repeats Section 5.4 | -1 |
| 7.3: the colour argument is signature 3 of Section 2.2; it is not stated a second time | 8 |
| conclusions: two sentences as one | 5 |
| conclusions: follows the merge above | -2 |
| acknowledgments: the data statement says where the notes are | 16 |
| 5.2: a sentence that only announces the next ones | 7 |
| 5.2: a question that only announces the answer | 5 |
| 4.8: two opening sentences as one | 0 |
| conclusions: a sentence that only announces the next one | 4 |
| 6.2: the rate of one star per search was given a page earlier | 8 |

Three kinds, as the owner named them:

- **Obvious to the reader:** unit conversions (km/s into million km per hour, au into km), what TIC and KIC
  numbers are, what ppm means, that flare stars are spotted and rotate, that the TESS Input Catalog rests on
  Gaia, that flare-free data hold no decay, that a threshold above the highest control is reached by none.
- **Needs less explanation:** the road map of sections, sentences that only announce the next one ("The
  motivation is modest", "That consequence is simple", "The consequence for a threshold is large", "How good is
  this estimate?"), sentences that only point at a figure or table, the converse of a list just given, the
  story of another search's false alarms in the introduction.
- **Said twice:** the point of difference from flare-template stacking, the rule of the rotation condition,
  the median and 99th percentile of the statistic, the rate of one false star per search, the colour argument,
  and the numbers in the summary of the star's case, which had been given in the three subsections above it.

Left as it was after the cut of the evening before: the star's case as three short subsections and a table.
Several paragraphs turned into a table is the third kind of place the owner named. The 21-page version remains
under the tag `paper-long-21-pages`.


## Added on 30 November 2026 (20:05 to 20:08): steps that differ from flare to flare

The owner asked (12:51 and 16:48) whether the step has to be the same after every flare, whether only part of
a swarm would react, and whether a swarm would give up part of itself; and proposed a sentence for the paper:
the step is there after all flares but hidden in the noise after the smaller ones. Checked against test 03 and
the saved simulated searches (`flarestack/extra/graded_check.py`, printout `paper/graded_check.txt`;
`notes/questions.md`, 3 to 5).

About 200 words in five places, no new section and no new figure. 18 pages as before; the abstract is unchanged.

| Place | What was added |
|---|---|
| The prediction, after the list of signatures | all-or-nothing is the simplest reaction; a plateau after only some flares, and one that grows with flare energy, are named as the other forms |
| Outcome of the search | without the energy condition the thresholds are 10.7 and 8.8 and no star is flagged; TIC 150188736 (z = 9.4) is matched by simulated decays in 11% of the searches; the other three stars that fail the energy condition fail the date condition too |
| The case of TIC 176980970 | after the 42 smaller flares a plateau of the fitted height would give 1,120 ppm, so the same plateau after every flare is excluded; a response that grows with flare energy is the third compatible reading, and one band cannot tell it from a decay |
| Arguments against the reaction | a swarm that gives up collectors brightens its star for good; the search requires an excess that ends |
| Limitations, item 8 | a response after a fraction of the flares enters the stack at that fraction of its height; one that grows with energy fails the energy condition by design |

Corrected on the way: "Four fail the energy condition: their excess is larger after their larger flares" was
true of three. In the fourth, KIC 11666309, the fitted heights are alike (765 and 607 ppm) and the smaller
half is not significant (z = 0.4), as the table beside it already said.

Not put in: the owner's sentence as worded. After the smaller flares the average is the quieter one (± 240
against ± 416 ppm), and a step of the same size is missing there by 4.9 sigma. The version that fits, a step
that grows with the flare, went in.

## Changed on 2 December 2026 (23:54 to 00:03 on 3 December): the owner's reading of the abstract

The owner marked three statements ("Not so sure about these statements"). Details in `notes/questions.md`,
section 7.

| Statement | The owner | What was done |
|---|---|---|
| abstract: "and be equally high after every large flare" | "for the last time are we confident?" | Confident for a swarm that reacts as a whole: the height is the share of the disk that was covered, the same each time. Not a statement about every reflex: a reaction by sector or a graded one gives missing or unequal steps (section 2.2 of the paper; `notes/questions.md`, 3). The abstract said it with no condition. It now reads "and, if the whole swarm reacted, be equally high after every large flare". The first sentence of the conclusions got the same condition ("if the whole of it reacted to stellar flares") |
| abstract: "No star is flagged." | "remove" | Removed. The abstract gives the outcome through the limits ("Fewer than ...") and through what it says of the first version's four stars. The introduction and the conclusions still say that the final search flags no star, and the conclusions that there is no evidence for the signature |
| introduction: "our own spacecraft already react in this way" | "shouldn't be plural? spacecrafts?" | Left. "Spacecraft" is the plural as well as the singular; the verb "react" shows the plural |

Corrected on the way: the acknowledgments said the work was produced "in November 2026". Section 7.5 was added
on 1 December and the abstract changed on 2 December, so it says "in November and December 2026".

My note on the second row: the abstract no longer says in words that the final search flagged nothing; a
reader takes it from the limits. Whether a clause should say it in other words is the owner's call.

18 pages as before, no undefined reference; the abstract has 220 words (was 219).

## Added on 3 December 2026 (20:01 to 20:18): the infrared prediction gets a chart and its place in the text

On the owner's questions of that afternoon (`notes/questions.md`, section 8): whether the paper says that
better hardware is needed, whether it says that visible and infrared light should be measured together, and
"we should put there a chart about it somewhere".

| Place | Before | Now |
|---|---|---|
| Figure 1 | (a) the geometry, (b) the step in visible light | a third panel (c) under (b) on the same time axis: in the mid-infrared a flare adds light, a swarm that has turned gives less until the same moment; the caption gives the sizes from section 7.2 |
| Section 2.2 | the fourth signature without a figure; "Only the first two signatures can be tested ..." | points to Figure 1(c); one sentence more: the fourth is the most direct, and existing data cannot test it |
| Section 7.2 | the drop "by up to these amounts"; a belt "about one thirtieth if it covers 3.5% of the sky"; "A flare decay and heated dust both add a positive excess" with no source for the flare | the uncovered photosphere adds f at every wavelength, so the drop is these amounts less f; a belt as tall as the stellar disk: emission 0.2 to 0.5% at 12 micrometres toward its plane, net drop 0.1 to 0.3%, at 21 micrometres 0.4 to 0.6%, at 4.6 micrometres either sign; five flares of TRAPPIST-1 at 4.5 micrometres as the source for what a flare does (Ducrot and others 2020, a new reference) |
| Section 7.3 | JWST fine enough, flares cannot be scheduled | plus: on a star that flares several times a day a day or two would hold many flares, and the infrared signature needs no optical plateau |
| Section 7.5 | three paragraphs | a fourth: the infrared drop comes from the whole swarm, (4/pi) cos b for a thin belt of flat collectors, at least half the in-plane depth from 87% of all directions against 1.2 to 13% for the plateau; no instrument known to us follows flare stars in the mid-infrared for weeks |
| Conclusions | three tests named for the open star; the infrared absent | the infrared drop named as the most direct test of the open star, and a new last paragraph on it as the signature not tested |

Checked before it went in (`flarestack/extra/infrared_directions.py`, printout `infrared_directions.txt`): my
formula for a thin belt, (4/pi) cos b, against the computed integral for belts of 2, 10, 30 and 60 degrees and
a shell (thin belt: 1.273, 1.103, 0.637 at 0, 30, 60 degrees; shell 1.000 everywhere; the mean over all
directions 1.0000 in every case); and the net change with the star's own uncovered light at 4.6, 7.7, 12 and
21 micrometres. The old sentence about a belt had two faults: it left out the star's own extra light, and it
took the average over all directions for what an observer in the plane sees (one part in 29 where it is one
in 22).

Layout: two headings (7.2 and 7.3) were left alone at the foot of a column after the figure grew. `\filbreak`
moved them but ends a column whenever the rest of the section does not fit, however much room is left, and
cost a page; a small macro `\roomfor{6}` starts a new column only if fewer than six lines are left.

19 pages (was 18), no undefined reference; the abstract was not touched (220 words). `paper_numbers.py`,
`paper_numbers.txt` and `numbers_luck.tex` are unchanged.

Later the same evening (21:16 to 21:21), on the owner's yes:

- **Abstract.** One sentence added after the description of the optical excess: "The swarm's thermal emission
  would fall for the same hours, so in the mid-infrared the star would dim where a flare brightens it;
  existing data cannot test this." The next sentence says "for the optical plateau ... with and without it"
  where it said "for it ... with and without such a plateau". 248 words (the limit is 250).
- **Section 7.2.** One sentence on a natural look-alike of the same sign, found while checking whether anyone
  had looked for infrared dips: earlier reports of infrared decrements during optical flares were not
  confirmed by simultaneous photometry of four large flares (Tofflemire and others 2012, a new reference).
- **Layout.** The rule against a heading alone at the foot of a column now applies to every section and
  subsection (`\section` and `\subsection` call `\roomfor{6}` first); the two calls by hand are gone. 19
  pages.

## Changed on 4 December 2026 (20:05 to 20:22): a section on the infrared, one closing section, a shorter abstract

Asked for by the owner that afternoon: more on the infrared ("perhaps having a section about it", "some visuals
or a couple of equations", "more cohesive"); a check for duplications and over-explaining; an abstract that is
"super focused and aligned with the title", done last; and near the end "why is the chance so big? Why can't we
detect this more precisely?" without complaint, with what it would take to deepen the result and not widen it.
The state before is the tag `paper-1-before-infrared-section`.

| Place | Before | Now |
|---|---|---|
| Abstract | 248 words: idea, optical prediction, infrared in one clause ("existing data cannot test this"), method, two ranges of limits, the first version's history, the open star, the lesson on calibration | 192 words: the idea, what it predicts in visible light and in the infrared, what was searched, one limit (fewer than 0.7% for 0.2% and 3 to 10 hr), the infrared result in one clause, the open star in two sentences ("perhaps a coincidence, but one we cannot explain"), what would decide. "No star is flagged." stays out; "if the whole swarm reacted" stays in |
| Introduction, last paragraph | the search in two versions | shorter; the infrared counterpart announced |
| Section 2.2 and Figure 1 | "existing data cannot test it"; numbers in the caption | point to the new Section 7 |
| Method, "The first version of the search" | a subsection | gone; its four differences are one sentence in Results |
| Results, "The first version and its four stars" | two paragraphs of history | one paragraph; the paragraph on the four stars, Table 4 and Figure 5 unchanged |
| Section 6.3, rotation | the rotating source in one sentence | the argument spelled out: a region is in view for at most half a rotation, and for the full half rotation only if the flare occurs as it comes round the limb |
| Section 6.3, the artificial schedule | one schedule | two sentences added: a hold of half a rotation chosen on purpose as a mark an observer can check (the owner's idea of 4 December), called speculative, with Arnold 2005 for artificial transits as signals |
| Section 6.4, summary | 234 words | 136: what only repeated the section is gone; the star's missing infrared measurement added |
| **New Section 7, "The infrared signature"** | spread over 2.2, 7.2, 7.3, 7.5 and the conclusions | 7.1 the prediction with Equations 6 to 8 (the swarm's emission, the net change with its direction factor, a flare's infrared share); 7.2 the test with 3.1 million WISE and NEOWISE exposures; 7.3 the result (the flux rises after flares and returns; at most 24% of the stars with a warm swarm in all directions; runs of low exposures no more than chance); 7.4 what the test does not reach (belts, cool collectors, the first hour, 12 micrometres, the open star); Figure 7 with three panels |
| Discussion, "What a plateau would imply" | with the infrared paragraph | optical only |
| **New Section 9, "Limits and next steps"** | "How the open case could be tested" (7.3), "What the search does not reach" (7.5), "Limitations" (8) | 9.1 where the measurement stops (four numbers: flares per star, noise of a stack and of one flare, decays as foreground, the infrared sampling; then the old paragraphs on the chain of conditions, size, the Fermi paradox, PLATO and ET); 9.2 what would take it deeper (more flares; timing the end flare by flare; colour and spectra; infrared); 9.3 the list of limitations, unchanged |
| Section 9.2, new paragraph | none | the forecast: for a region on the equator of a star seen equator-on the excess of one flare lasts to within 0.34 hr of half a rotation with probability 0.046, of three flares 1 in 10,000, of all 14 flares 2 in 10^19; worded as the probability of an observation under one model, not of a natural origin; what a 30-cm telescope with arcsecond pixels would gain |
| Conclusions | 495 words, the infrared as "the signature we could not test" | 433 words: the infrared result and its limit; the open star; what limits the result and the next step |
| References | | Howard and others 2023 added (JWST, flares below 5300 K in the near-infrared) |
| Layout | `\roomfor{6}` before every heading | a subsection that follows a section heading directly stays with it; sections ask for 9 lines |

Checked before it went in:

- Equation 6 and the numbers of Section 7.1 against `paper_numbers.py` (new last block) and
  `flarestack/extra/infrared_directions.py`; Equation 8 against `flarestack/extra/infrared_vs_visible.py` over
  flare temperatures from 3600 to 10,000 K.
- The forecast against random draws (`flarestack/extra/one_flare_noise.py`, printout `one_flare_noise.txt`):
  0.0463 by the formula, 0.0462 drawn.
- **The telescope sentence came out weaker than the notes of 24 November had it.** Those notes counted photon
  noise only and concluded that a 30-cm mirror shows the step "in every single hour of every single flare".
  The star's 150 flare-free curves show that an hourly mean of one flare scatters by 0.19 to 0.24%, of which
  0.17% is uncorrelated from bin to bin and 0.08 to 0.17% is correlated (the star's own variability, or the
  instrument and the detrending; these data cannot tell). A larger telescope removes only the first part. The
  paper says so, and gives what is certain: without the uncorrelated part the test on new flares needs 8 and
  17 flares where it needs 16 and 36.
- Every number of the abstract against the body: 4914 stars; three million exposures (3,136,258); "fewer than
  0.7%" holds for both samples at 0.2% and 3 to 10 hr (TESS 0.38 to 0.70%, Kepler 0.18 to 0.44%); 14 flares.
- The journal's guidance on abstracts, opened: "a single paragraph of not more than 250 words" that should
  "summarize concisely the content and conclusions of the article" (AAS, manuscript preparation). Well-known
  abstracts of the genre were not opened yet; that is for the reading pass.
- Sources opened for this change: [Arnold 2005](https://arxiv.org/abs/astro-ph/0503580) (abstract: transits of
  artificial objects "could be used for the emission of attention-getting signals");
  [Howard and others 2023](https://arxiv.org/abs/2310.03792) and its record at Crossref;
  [AAS, manuscript preparation](https://journals.aas.org/manuscript-preparation/). The PLATO mission paper's
  abstract could only be read through a summary again (26 cameras of 12 cm); no new number of PLATO went in.
  A page of NASA on the TESS telescope returned "not found"; the paper says "a lens of about 10 cm", as the
  notes of 24 November have it.

Numbers: 21 pages (19 before), main text about 12,000 words (10,650 before, same count), abstract 192 words,
seven figures, eight numbered equations, no undefined reference. **The paper is two pages longer than before;
the reading pass for length is the next job** (sentence by sentence; the target told to the owner is no more
than 19 pages).

A slip to record: the word counts per section given to the owner at 16:20 were too low (the counting script
dropped everything after a percent sign on a line). Right figures before the change: the first version's
history 106 words in the Method and about 200 in the Results; the summary of the star's section 234; the three
parts on limits and tests 1,412 (549, 448 and 415); the conclusions 495.

## Read sentence by sentence on 4 December 2026 (22:01 to 22:06), before submission

On the owner's word that evening: "Do the sentence by sentence final check and corrections and we submit
tonight". The state before is the tag `paper-1-before-reading-pass`. The job set for Saturday morning was
cancelled; this is that job.

**What went out, and why** (345 words by the source):

| Place | What was there | Now | Why |
|---|---|---|---|
| Introduction | how often Starlink avoids collisions, with a second web address in the footnote | the edge-on flight in the storm of 2022 only | the count is beside the point; the edge-on flight is the parallel |
| Section 2.3 | "of order ... in the stronger flux close to a star" | plainer | wording |
| Section 3.2 | the quality bits one by one and their bitmask | the bitmask | said twice |
| Sections 3.3 and 5.5 | the two hot Kepler stars described in both | in Section 3.3 only, with their names | said twice |
| Section 5.5 | the share of random seeds in which each of the four stars is flagged | a pointer to Table 4 | the table holds the numbers |
| Section 7.1 | two earlier infrared observations of flares, in 60 words | in 48 | over-explained |
| Sections 8.1, 9.1 and conclusions | the size of the structures three times; the belt's share of stars twice | once each (Section 9.1 has the size, Section 8.1 the share) | said twice and three times |
| Section 9.3 | ten limitations | six, and one sentence that points to the five stated where they arise (the simulated decays, the energy condition, the two ways of finding flares, the stars with too few flares, the form of the injected plateaus) | four items repeated the Method and the Results |

**Corrections** (found by the check):

- Section 7.2 said that WISE and NEOWISE observed "from 2010 to 2024". The record has a gap from 2011 to 2013;
  it now says "in 2010-2011 and from 2013 to 2024".
- "Data and code availability" promised that the per-star stacks "are archived with the release of the code
  that accompanies this paper". No such archive exists. It now says that the stacks (0.55 GB) and the infrared
  exposures (0.4 GB) are not in the repository, that the code rebuilds them from MAST and IRSA, and that they
  are available on request through the repository.
- The sentence on PLATO was checked word for word in the mission paper's full text (it had been read through a
  summary): 26 cameras, 24 of them in white light and read every 25 seconds, a minimum of two years of
  continuous observation per field. It stands.

**Checked and found in order**: no doubled words or stray punctuation; every reference has its label and every
citation its record (six records of `refs.bib` are not cited, which is harmless); the numbers of the new
sections against `paper_numbers.txt` and `one_flare_noise.txt`; the abstract's numbers against the body; no
heading alone at the foot of a column (contact sheets); the files for arXiv build by themselves apart from
the reference list, which Tectonic insists on rebuilding (arXiv uses the `.bbl` as supplied).

**The abstract against well-known ones** (opened through arXiv's own interface): Boyajian and others 2016 has
257 words in 11 sentences, Wright and others 2016 has 227 words in 11 sentences; both go from what is known,
to what was done, to what was found, to what should follow. Ours has 192 words in 9 sentences in the same
order, under the journal's limit of 250. Nothing was changed in it.

**Length, said plainly**: 21 pages, the last a third full; 11,666 words of main text (12,009 before the pass,
10,647 before the infrared section). The owner had been told "no longer than 19 pages". That is not met: what
was said twice is out, and what is left is content. Reaching 20 pages would take about 400 words more or one
float; 19 pages about 1,400 words or two. The float whose content is fully carried elsewhere is Figure 4 (the
sensitivity curves; Table 2 holds the same numbers), about a third of a page. Nothing of that kind was cut
without the owner's word.

Sources opened for this pass: the abstracts of [Boyajian and others 2016](https://arxiv.org/abs/1509.03622) and
[Wright and others 2016](https://arxiv.org/abs/1510.04606), and the abstract and full text of
[Rauer and others 2024, "The PLATO Mission"](https://arxiv.org/abs/2406.05447).

## Compiled the way arXiv compiles on 4 December 2026 (22:45 to 23:19)

The owner: "Install compiler and test the paper". Until then the paper had only been built with Tectonic.

Installed: pdfLaTeX of TeX Live 2026 from CTAN (basic scheme plus the packages the paper loads, in
`~/texlive-paper-test`, 0.3 GB), and a copy of TeX Live 2025 as it stood on 3 August 2025
(`registry.gitlab.com/islandoftex/images/texlive:TL2025-2025-08-03-full`, a Docker image of 5.3 GB). arXiv's help
page says it compiles with TeX Live 2025 by default, "state from 2025-08-03", and offers 2023 as the alternative.

What the test found, in the order found:

1. **TeX Live no longer ships the class.** Since 4 August 2025 the `aastex` package holds only `aastex701.cls`.
   `aastex631.cls` (LaTeX Project Public License) is now in this folder and in the package for arXiv. It is
   byte for byte the file in arXiv's TeX Live 2025.
2. **The paper did not compile in arXiv's default TeX Live.** pdfLaTeX stopped at the `\enddata` of Table 5 with
   "Extra \or". arXiv's page lists the clash ("aastex version 6 and 7") without a remedy. Tests with a small file
   in that TeX Live: a `deluxetable` with `l`, `c`, `r` columns and `\multicolumn` compiles; any `p{}` column
   fails; rolling `array` back before the class fails in another way; rolling the whole kernel back with
   `latexrelease` compiles but changes everything else too, so it was not used.
   **Change:** Table 5 has the columns `ll`, and each row is written `\checkrow{...}{...}`, which sets two
   `\parbox`es of the widths the `p{}` columns had (0.36 and 0.50 of the text width), with the struts that a
   `p{}` column adds. Compared on the page before and after: the same lines, the same breaks, rows within a
   pixel at 100 dots per inch.
3. **Result.** The package, unpacked into an empty folder, four passes of pdfLaTeX in that TeX Live: 21 pages,
   no error, no unresolved reference, 46 fonts, all embedded. Tables 1 to 4 have their rules at the same rows
   as in the Tectonic build. The same package compiles with pdfLaTeX of TeX Live 2026 and with Tectonic, whose
   PDF has the same words on every page as before the change.
4. **arXiv's PDF will not be line for line the PDF in this folder.** Tectonic sets the text in Latin Modern,
   pdfLaTeX in Computer Modern, so some lines break at other words. The columns end at the same places through
   page 16. On pages 17 to 19 three columns end 5, 11 and 9 lines early before a heading; columns on pages 7,
   13 and 15 do the same in both builds. No heading is left at the foot of a column in either. Still 21 pages.

Looked at and left as it is:

- The five footnotes are 10.9 pt (4 mm) wider than their column in every build. A test file with nothing but
  the class and one footnote gives the same warning, so it is how AASTeX 6.3.1 sets footnotes.
- "Draft version" prints the date of compilation. arXiv's page advises against `\today` in a `\date` field; the
  class prints this line by itself, as in other AASTeX papers on arXiv.
- No `\pdfoutput` line: arXiv's page says not to set it; the processor is chosen in the form.
- arXiv's TeX Live 2023 was not tried.
- File names agree with the source in upper and lower case, and no file in the package is unused.

One mistake of the test itself, for the next time: sending pdfLaTeX's console output to `<name>.out` overwrites
the file in which hyperref keeps its bookmarks, and the next pass fails with "Missing { inserted".

## Changed on 4 December 2026 (23:21 to 23:30): the turn is an example, not the reaction

The owner: "we said in the paper that this satellite would move sideways, like the maneuver would be to position
sideways. Having said that, it could be something else, and this is just an example. It could be folding or
something completely different."

Where the paper stood: the introduction ("Whatever the reaction, if it changes the area...") and Section 2.1
(tumbling, folding) already allowed other reactions. The abstract, Figure 1 and the later sections spoke only
of collectors that "turn edge-on" and "stay turned".

Changed, sixteen places:

1. **Abstract.** "If the collectors of a swarm presented less area to their star for hours after each large
   flare, for example by turning edge-on or by folding, the star would brighten by the fraction of its disk
   they uncovered". 204 words (was 192).
2. **Section 2.1, rewritten.** First what the prediction requires of the reaction: that it reduce the area the
   collectors present to their star, which for a collector in transit is the area the observer sees uncovered.
   Then: "We do not know what form such a reaction would take, and the search does not depend on it. Our example
   throughout is a turn, the simplest case." Folding or furling give the same result, a partial reaction (the
   two tumbles) a lower plateau. $f$ is now defined as the fraction of the disk the reaction uncovers. One
   sentence on the opposite case: a reaction that enlarged the area in view would dim the star, and the search
   looks for a rise only (the plateau's height is fitted non-negative: Section 4.3, `nnls_grid` in the code).
3. **Section 2.2, last paragraph.** "reacted" for "turned" (twice).
4. **Figure 1, caption.** Panel (a) is "the example of a turn"; "Any other reaction that uncovers the disk, such
   as folding, gives the same curves." The drawing is unchanged.
5. **Section 2.3.** The time the reaction takes is "estimate[d] for a turn"; the second time scale is named.
6. **Sections 6.3, 7.3, 8.2 and the caption of Figure 7.** "hold their changed state", "for as long as the
   reaction lasts", "while the reaction lasts", "reacted", "in the changed state", where the text had "stay
   turned" and "turned" (six places).
7. **Section 7.1.** "While the reaction lasts and the collectors intercept nothing, this emission is missing":
   the full withdrawal that the formula assumes is now said.
8. **Section 8.2.** The area in front of the star is $f\pi R_\star^2$ "if the reaction uncovers all of it ...
   and more if it uncovers a part".
9. **Section 8.3.** "presenting less area does not reduce the dose that penetrating particles deliver to a thin
   sheet" (was "a change of attitude"); "It also avoids the ... flash" (was "A turn also avoids"). Checked
   before writing: particles that pass through leave energy in proportion to the mass they cross, so for
   particles from all directions the dose of a thin sheet is the same turned or folded, as long as the folded
   stack stays thin.

Not changed: the drawing of Figure 1, the title, the conclusions (they say "if it reacted to stellar flares").
Outside the paper: the abstract in `arxiv-metadata.txt` and the texts in the Google doc follow the paper; the
public page and the table of ideas in the top README still describe the turn only.

**The rule for headings, replaced in the same sitting.** The added lines in Section 2 moved every later page
break, and the old `\roomfor` (stretchable glue and a penalty) answered with gaps of 12 to 17 lines at the foot
of three columns and put the heading of Section 7 at the very foot of a column with two lines of text. The new
`\roomfor` measures the room left in the column, as the needspace package does, and starts a new column only
when fewer than 9 lines (section) or 6 lines (subsection) are left. Result in arXiv's build and in Tectonic's,
which now break their pages at the same places: 21 pages; no column ends more than 5 lines early before a
heading; each of the 45 headings has at least 5 lines below it; the last page is 40% full. This replaces
point 4 of the section above (the gaps on pages 17 to 19 are gone).

Compiled again the way arXiv compiles (package repacked at 23:28; four passes; 21 pages; no error; no
unresolved reference; all fonts embedded), with pdfLaTeX of TeX Live 2026 and with Tectonic. Length: about
170 words more of main text.

## Changed on 7 December 2026 (16:17 to 16:20): Davenport's limb idea credited; a limitation on decay shapes

After Davenport et al. 2014 (arXiv:1411.3723) and Davenport et al. 2022 (arXiv:2206.04092) were read and set
against this paper (owner's request; see `notes/questions.md`,
section 10), the owner: "add these improvements to the paper that you just mentioned".

1. **Section 6.3.** After the sentence on an origin tied to the rotation: "Davenport et al. (2014) proposed such
   an origin for one flare on GJ 1243 whose slow, almost linear decay their template could not fit: a flare
   near the limb that rotates out of view." The paper already tested this mechanism; it did not credit him.
2. **Section 9.3**, a new second item (the lead-in now says "Seven others remain"): the simulated decays take
   their shapes from the decay model (the 2014 template with slow tails; the 2022 template of Tovar Mendoza
   et al. was not tried), so decays outside that family, such as the slow, almost linear decays among the
   poorly fitted flares of GJ 1243, mostly energetic ones, are not represented; if such decays are common
   among the large flares we stack, false plateaus are more frequent than the simulations say, which would
   weaken the limits and make the excess of TIC 176980970 easier to ascribe to chance.

119 words more. Still 21 pages; reference list unchanged; no heading at the foot of a column. Package repacked
at 16:18 and compiled in arXiv's TeX Live 2025 state: four passes, no error, no unresolved reference, all
fonts embedded. The new PDF went to the public copy alone (public commit 3adb4a6).


## Changed on 7 December 2026 (22:05 to 22:12): Pietras et al. 2022 cited

The record of Pietras, Falewicz, Siarkowski, Bicz and Preś 2022 (ApJ 935, 143; arXiv:2207.11039) had been in
`refs.bib` since the first draft. The paper cited it, with Günther et al. 2020, in one sentence of Section 3.1
("Large published samples of TESS flare stars ... overlap these lists") until the reading of 29 November took
that sentence out. The owner, 7 December: "we should add the citation of that paper regardless right now if it
is relevant enough". Its abstract and the passages on the method, the results and the flare profiles were
read (not every page): 329,176 stars of sectors 1 to 39, 25,229 of
them flaring, 147,683 flares; each flare fitted with one profile (Gryciuk et al. 2017: a Gaussian heating
function convolved with an exponential decay) or with two; about 60% need one, about 40% two; with two
profiles a fast component (direct heating by non-thermal electrons) and a slower one, which the authors
suggest may come from back-warming, and the slower one dominates the decay; flares above 10^35 erg are usually fitted with
two; their three average profiles differ from the template of Davenport et al. 2014 after about two widths
at half maximum, which the authors say may be related to different ways of determining the end of a flare.
Relevant to the decay phase as a look-alike and to the limitation on decay shapes, so cited in two places:

1. **Section 2.3, the decay phase**, after the sentence on fast and slow components: "In TESS data, flares
   above 10^35 erg are usually fitted with two profiles, the slower of which dominates the decay (Pietras et
   al. 2022)."
2. **Section 9.3, item 2**: "Neither the updated template of Tovar Mendoza et al. (2022) nor the profiles that
   Pietras et al. (2022) fitted to TESS flares were tried. The average profiles of the latter differ from that
   template beyond about 2 t1/2 after the peak, which their authors suggest may come from how the end of a
   flare is determined." "Decays outside that family" became "Decays outside the family of our model", so
   that it is clear which family is meant. A two-profile decay is not claimed to lie outside that family: the
   decay model already has slow exponential tails.

Not done: their catalogue (25,229 flaring stars; the paper says it is available in machine-readable form) was not one of the
three from which TESS targets were chosen (Section 3.1), and how many of its stars with 20 or more flares are
missing from our 20,842 has not been checked.

About 65 words more. Still 21 pages; 53 references; each of the 45 headings has at least 5 lines below it;
no heading at the foot of a column. Package repacked at 22:09 and compiled in arXiv's TeX Live 2025 state:
four passes, 21 pages, no error, no unresolved reference, all fonts embedded.

## Changed on 7 December 2026 (22:13 to 22:22): the abstract gives the motive, protection

The owner, reading the abstract: it goes straight into the action (turning edge-on, folding) without saying
why anyone would do that; the first or second sentence needs the word protection ("the why is to protect,
avoid destruction"). The owner also thought of a swarm that sends collectors it cannot save to another orbit,
and thought it too much for the paper. It is in the paper already: Section 8.3 ends with "a swarm that gives up
collectors it can no longer control: its star brightens for good, and this search requires an excess that
ends". Nothing added for it.

1. **Abstract**, second and third sentences. Before: "We propose and test an active one, the flare reflex. If
   the collectors of a swarm presented less area to their star for hours after each large flare, for example
   by turning edge-on or by folding, the star would brighten ..." Now: "We propose and test an active one, the
   flare reflex, by which the collectors of a swarm would protect themselves from their star's large flares. If
   they presented less area to the star for hours after each large flare, for example by turning edge-on or by
   folding, the star would brighten ..." 215 words (204 before; the journal allows 250).
2. **Introduction**, second paragraph: "Here we consider a structure that reacts to a flare to protect itself." (was
   "... reacts to a flare."), so that the paper's own definition says the same as the abstract; the spacecraft
   that protect their solar arrays follow in the next sentence, as before.

What the protection would be against is left to Section 8.3, which already sets it out: presenting less area
does not reduce the dose of penetrating protons, but it reduces what stops in the collector (the charge,
momentum and energy of the ejecta's plasma) and the flash.

Still 21 pages; each of the 45 headings has at least 5 lines below it; no heading at the foot of a column.
Package repacked at 22:17 and compiled in arXiv's TeX Live 2025 state: four passes, 21 pages, no error, no
unresolved reference, all fonts embedded. `arxiv-metadata.txt` carries the new abstract.

## Changed on 7 December 2026 (22:26 to 22:30): the end of the excess in hours

Asked whether the abstract should give the end of the excess in hours and not as "at half the star's rotation
period", the owner said: "Yes, definitely." The abstract now reads "It ends about 7.5 hr after
the flares, close to half the star's rotation period: perhaps a coincidence, but one we cannot explain." (was "It ends at
half the star's rotation period: ..."; 222 words). The Conclusions said the same as the abstract and were changed with
it: "The excess ends 7.5 hr after the flares, close to half the rotation period of the star (7.34 hr), a coincidence
that neither chance nor a source that rotates with the star accounts for well, ..." Section 6, which gives the numbers
(7.5 hr against 7.34 hr), is unchanged. The end at 7.5 hr holds with every flare profile of test 16.

Still 21 pages; each of the 45 headings has at least 5 lines below it; no heading at the foot of a column. Package
repacked at 22:27 and compiled in arXiv's TeX Live 2025 state: four passes, 21 pages, no error, no unresolved
reference, all fonts embedded. `arxiv-metadata.txt` and the Google doc carry the new abstract.

Not changed yet, waiting for the owner: what test 16 (the profiles of Pietras et al. in place of Davenport's template)
would add to Section 6 and to item 2 of Section 9.3. (Done on 8 December, next section.)

## Changed on 8 December 2026 (09:15 to 09:30): two sentences corrected after a review of the day before

The changes of 7 December were read again against their sources (Davenport et al. 2014, arXiv:1411.3723, section 6;
Pietras et al. 2022, arXiv:2207.11039, sections 3.2, 4.2 and 5 and Table 2; the journal reference against Crossref).
The citation, the sentence in Section 2.3 and the limb credit in Section 6.3 hold. Two things did not, and the owner
said: "apply the fixes you noticed".

1. **Section 9.3, item 2.** It said "the slow, almost linear decays among the poorly fitted flares of GJ 1243,
   mostly energetic ones". Davenport et al. describe one such flare, a complex event of high energy whose decay is
   almost linear for over an hour, and say of the poorly fitted flares (49 events, 1.3%) that they are
   preferentially of higher energy. Now: "such as the slow, almost linear decay of one energetic flare of GJ 1243;
   the 1.3% of the flares of that star that the template fits poorly are preferentially energetic".
2. **The same item** said that the profiles of Pietras et al. "were not tried". Since test 16 they have been, for
   TIC 176980970. Now: "With them in place of the template, z of TIC 176980970 changes from 7.67 to between 7.78 and
   7.90, and the plateau keeps its height and its end; the samples were not searched again. This is a weak test: the
   decay model fits the stretch q and adds slow tails, so the decay rate of the template itself hardly enters." The
   sentence on Tovar Mendoza et al. 2022 stands alone ("was not tried"), and the profiles "fall faster than" the
   template, not merely "differ from" it (worked out from their Table 2: at 5 widths after the peak they keep 0.3% to
   1.4% of the peak, the template 7.6%). Why the test is weak, with the numbers: the last section of the note of
   test 16. Simulated decays of all stars with one of the profiles exist (thresholds 10.0 and 8.6 in place of 9.2
   and 8.3, the rise mostly from one star and from a grid of stretches too short for the faster profile); the search
   with them was not run, so they are not in the paper.
3. **Section 6.3**: "proposed such an origin" is now "suggested such an origin"; the authors call it speculation.

The Acknowledgments name Claude Fable 5.2 and are unchanged. For the record: about 100 words of the text as it now
stands (the limb credit, one sentence in Section 2.3, the motive in the abstract and the Introduction, the end in
hours in the abstract and the Conclusions) were drafted on 7 December by Claude Opus 5.5 and read against their
sources by Claude Fable 5.2 on 8 December; item 2 of Section 9.3 is rewritten.

About 60 words more. Still 21 pages; the heading of Section 10 has the rest of its column below it in both builds; no
heading at the foot of a column. Package repacked at 09:25 and compiled in arXiv's TeX Live 2025 state: four passes,
21 pages, no error, no unresolved reference, all fonts embedded.
