# Outline of the paper on idea 1

First sitting, 28 November 2026. This is a plan, not text of the paper. No LaTeX yet. Every number below
names the note it comes from; "README" is `notes/idea-1-flare-reflex/README.md`, "T02" is
`notes/idea-1-flare-reflex/test-02-…md`, and so on. Numbers are copied, none is new.

## 0. Frame

- **Working title.** "A flare-stacking test for reactive megastructures: a search of 3,846 TESS and Kepler
  flare stars for a constant post-flare brightening". Shorter alternative: "Do any flare stars brighten by a
  fixed amount after their largest flares? A technosignature test with TESS and Kepler".
- **arXiv section.** astro-ph.SR, cross-listed to astro-ph.IM.
- **Length.** 10 to 12 pages in two columns, 7 figures, 4 tables, about 35 references.
- **Order.** Method and its limits first, the two stars after. The headline result is the upper limit ("no
  star passes every check and the second look, except two that stay unexplained"), not the two stars.
- **Claim ceiling.** "Two stars pass all automatic checks and are not explained by the checks we ran." The
  word used for them is "candidate signal" at most, and "unexplained" is preferred. Never "detection",
  "evidence", "consistent with a swarm" as a headline. The paper states its own judgement: an ordinary flare
  decay is the more likely reading (README, "Where it stands").
- **Not in the paper.** The other three ideas; the probability judgements (70%, 75%, 35%); Starlink sizes and
  doubling times; telescope prices; the argument that panels stay turned to wait out fast protons (dropped on
  27 November: protons are isotropic and pass through a thin sheet; README, correction of 27 November).
- **AI disclosure.** A paragraph in the acknowledgements and one sentence in section 10: the idea is the
  author's; analysis, code and text were produced with an AI assistant (named with its version); the author
  takes responsibility for the content. The assistant is not an author (arXiv's rule).

## What the four model papers do (read for form on 28 November)

| Paper | Section order | What we take from it |
|---|---|---|
| [Tovar Mendoza and others 2022](https://arxiv.org/abs/2205.05706) (flare template from stacked GJ 1243 flares) | introduction, sample, starspot model, flare model, stacking, fit, applications, discussion and conclusions | The field's words for our steps: "white-light flares", "classical" against "complex" flares, "cadence", "detrending", "stacking", "flare template", t½ and relative flux. Our stacking differs in one point that must be stated in one sentence: they scale each flare in time and amplitude, we do not. Code released on GitHub and said so in the abstract. |
| [Suazo and others 2024, Project Hephaistos II](https://arxiv.org/abs/2405.02927) (seven Dyson-sphere candidates) | introduction, methods (data, models, each filter as its own subsection, "sources rejected so far"), results with "potential contamination", discussion, conclusions, data availability | How to present a pipeline of cuts with a flowchart and a count after each cut. Candidates are called "candidates", "deserving of further analysis"; the abstract says natural phenomena "cannot easily account" for them, and the discussion is mostly about how they could be natural and which follow-up would tell. |
| [Wheeler and Kipping 2019](https://arxiv.org/abs/1903.09213) (the Weird Detector) | introduction, methodology (principles and assumptions first), recovery of known catalogues, novel detections, false positives, discussion | A statistic defined before any data; "flagged signals" for what the algorithm returns, separate from vetted ones; a section on false positives. Note: this is a flagging paper, not a null-result paper as I had described it, and the authors say they avoided injection and recovery because they had no specific signal shape. We do have one, so we use injection and recovery and say why. |
| [Boyajian and others 2016](https://arxiv.org/abs/1509.03622) (the first paper on KIC 8462852; opened for the first time today) | introduction, data (one subsection per kind of measurement), possible explanations (instrumental, intrinsic, extrinsic), scenario-independent constraints, specific scenarios, summary | The order for our section 7: instrument and processing first, then the star itself, then things around it. "Scenario-independent constraints" before any scenario. Each scenario ends with what it explains and what it does not. Megastructures are not mentioned at all. |
| [Wright and others 2016](https://arxiv.org/abs/1510.04606) (the megastructure signatures list; the link on our page under "Boyajian" is this one) | signatures, then "confounding natural sources" for each | Our signature is not in their list; the paper says so with this citation. Their pairing of each signature with its natural confounders is the model for our section 3.3. |

Wording habits seen in all of them: first person plural, past tense for what was done, "we find", "we
caution", "consistent with", "cannot be distinguished from", "we defer". Numbers in ppm or per cent with an
uncertainty. Our plain words map as follows.

| In the notes | In the paper |
|---|---|
| step | constant post-flare flux excess; "plateau" for the shape |
| afterglow | gradual decay phase, flare tail |
| adding up flares in true time and brightness | superposed epoch analysis; unscaled stack |
| fake steps found again | injection and recovery; recovery fraction |
| score, chance alone, threshold | detection statistic, null distribution from flare-free epochs, threshold |
| upside-down check, false flares | inverted light-curve test, false flare detections |
| the star's turn | rotation period, rotational modulation |
| flare energy in seconds | equivalent duration |
| hot stars | T_eff above 6,500 K |
| heat glow | thermal (mid-infrared) emission, infrared excess |
| panels turned edge-on | reduced covering fraction along the line of sight |
| gas cloud | coronal mass ejection (CME) |
| second look | vetting |

## 1. Summary (abstract, about 200 words)

1. Context: megastructure searches look for static signs (infrared excess, odd transits). One sentence.
2. Idea: a swarm of collectors that changes its attitude after a large flare would uncover the star by a fixed
   fraction for hours. Prediction: a flux excess after large flares that is level, ends abruptly, and does not
   scale with flare energy.
3. Method: unscaled stacking of each star's largest flares, a model comparison (decay alone against decay plus
   plateau), a null distribution from flare-free epochs, four shape and repeat checks, injection and recovery.
4. Data: 2,678 TESS stars searched (1,999 testable) and 2,236 Kepler stars (1,847 testable). T09 5.3; T05 5.5.
5. Result: recovery of a 0.2%, 3-hour plateau in about half of the TESS stars and of a 0.05%, 6-hour plateau in
   about a third of the Kepler stars. README, "Where it stands". Four stars pass all automatic checks in the
   final searches; vetting explains two as energy-dependent decay. Two remain: TIC 176980970 (0.13% until 7.5
   h, 14 flares) and KIC 6219880 (0.017% until 5 h, 15 flares).
6. Statement: neither is claimed as a detection; the statistic is unstable at this number of flares; the
   deciding test (about 50 large flares per star, or simultaneous infrared) is described. Code and tables are
   public.

## 2. Introduction

- 2.1 Searches for megastructures so far: waste heat (Hephaistos II; the Ĝ papers), transits of structures
  (Wright and others 2016), Boyajian's star as the case study of how such a claim is tested. Only sources we
  have opened: those on the page's source list.
- 2.2 What exists next to our idea (README, "What is new"): flares as a probe of passive circumstellar
  material, by light echo (King and Bromley 2025) and by thermal echo (Arimatsu and Kamizuka 2022); a
  stationary shield as a technosignature (Lingam and Loeb 2017); flare stacking with scaling (Davenport 2014;
  Tovar Mendoza 2022). Stated as "to our knowledge", with the list of search terms and dates in a footnote or
  appendix (README, searches of 12, 13 and 19 November).
- 2.3 Why a reaction is plausible enough to test, in three sentences and no probability: spacecraft that go
  near the Sun already change attitude to protect their arrays (Solar Orbiter, ESA 2024; Parker Solar Probe,
  NASA); the one large constellation in orbit manoeuvres autonomously and has flown edge-on in a storm (README,
  "Would builders really do it?"). Stated as motivation only. The counter-arguments go to section 8.
- 2.4 What this paper does, and the plan of the paper.

## 3. The prediction

- 3.1 Geometry. Collectors between us and the star that turn edge-on to the star are edge-on to us. The flux
  rises by the covered fraction f. The same holds for folding or tumbling, with a lower amplitude: 2/π = 64%
  of the face for tumbling about one axis, 50% for random tumbling (README, "The reflex need not be a turn").
- 3.2 Three signatures (README, "What it predicts"): (i) a plateau with an abrupt end; (ii) the same height
  after every flare above some threshold energy, zero below it; (iii) a drop in thermal emission during the
  plateau.
- 3.3 What falsifies it for a given star (README, "What would kill it"): excess that scales with flare energy;
  excess bluer than the photosphere; excess that tracks rotation.
- 3.4 Natural look-alikes, each paired with the signature it breaks (README, "What nature does"): gradual
  decay phase (scales with energy, declines, blue); pre- and post-flare dips; co-rotating material in young
  rapid rotators rearranged by a flare (tied to rotation phase); dust removed by a flare (does not return).
- 3.5 Time scales, as constraints and not as predictions: turn-over time by radiation pressure, under a minute
  for 10 m and about an hour for 10 km at 5 g m⁻² (README, "Does the physics hold up?"); CME travel time as an
  upper bound on distance only (section 8).

## 4. Data

- 4.1 Target lists. Catalogues are used only to choose stars.
  - Yang and others 2023: 60,810 flares, 13,510 stars, TESS sectors 1 to 30 (T02 3; T04).
  - Seli and others 2025: 121,895 flares, 15,130 stars, sectors 1 to 69; 6,896 new to us (T07 3).
  - Lin and others 2024: 18,032 stars, 249,562 flares, sectors 1 to 72; 776 new stars run (T09 3).
  - Kepler: Yang and Liu 2019, 162,262 flares on 3,420 stars (T05 3).
- 4.2 Light curves. TESS: SPOC 2-minute PDCSAP flux with the standard quality mask (T02 3), plus 200-second
  full-frame light curves for 826 of the stars searched (T08; T09 5.3). Kepler: long cadence, 29.4 minutes
  (T05 4). To check in the second sitting: the exact data products and their citations (SPOC, QLP or TESS-SPOC
  for the full-frame curves; Kepler data release).
- 4.3 Sample cuts, as a flow table with counts (model: Hephaistos II, figure 1). TESS: 20,842 stars run, 3,564
  with curves, 884 removed (T_eff above 6,500 K, or false flare detections), 2,678 searched, 1,999 testable
  (T09 5.3). Kepler: 3,420 run, 2,290 with curves, 54 hot removed, 2,236 searched, 1,847 testable (T05 5.4,
  5.5). "Testable" means 12 usable large flares.
- 4.4 Stellar parameters for the two stars: TESS Input Catalog v8 and Gaia DR3 (README, table "What the stars
  are").

## 5. Method

- 5.1 Flare identification. TESS: at least 3 consecutive points more than 3σ above a running median (T02 4).
  Kepler: the published flare list, because our finder mistook rotational modulation for flares at 30-minute
  cadence (T05 5.1 and 9).
- 5.2 Inverted light-curve test. The finder is run on the inverted light curve; a star with 0.3 or more dips
  per flare is removed. 21% of the TESS stars failed, 9% of those cooler than 4,000 K and 37 to 47% of the
  warmer ones; the threshold is the same for cuts at 0.2, 0.3 and 0.5 (T07 5.8).
- 5.3 Removing rotational modulation. Stars with periods up to 2.5 days (TESS) or 6 days (Kepler) are compared
  with themselves 1 to 6 rotations earlier and later; the 12 hours after each large flare are never used as
  reference (T02 4; T05 4).
- 5.4 Selecting large flares. The most selective class by equivalent duration (top 5, 10, 25 or 50%) that
  still leaves 15 usable, isolated flares (T02 4).
- 5.5 The unscaled stack. Windows aligned on the flare peak, baseline from the hours before the flare and
  after the test window; two window sets, 0 to 4 h and 0 to 12 h (T02 4). State the difference from Tovar
  Mendoza and others: no scaling in time or amplitude, because scaling would smear a plateau of fixed height.
- 5.6 Model comparison. Decay model: flare template plus a slow tail that scales with energy plus a slow tail
  common to all flares. Alternative: the same plus a level excess that ends at a free time. The statistic is
  the improvement in fit, in units of the scatter of the same fit on the star's flare-free stacks (T02 4;
  T03 5.1). To write out in the second sitting from `flarestack/afterglow.py`: the exact formula, number of
  free parameters, and the grid of end times.
- 5.7 Null distribution and threshold. The same fit at 4,000 random flare-free epochs per star and at matched
  rotation phase; the threshold is 0.5 above the highest null score of the whole run: 6.67 for TESS (highest
  null 6.17), 6.0 for Kepler (5.5) (T09 5.3; T05 5.5). Say plainly that this is an empirical threshold and not
  a false-alarm probability.
- 5.8 Shape and repeat checks (T02 4): level (early over late excess between 0.5 and 2); end not at a whole
  number of rotations; same height in the smaller and larger half of the flares within a factor of 2; same in
  the earlier and later half.
- 5.9 Injection and recovery. Plateaus of 0.05 to 1% and 1.5 to 10 h injected into every testable star and run
  through all five checks (T02 5.3; T09 5.3; T05 5.5).
- 5.10 Vetting of stars that pass: excess after the smaller flares, excess in bins of equivalent duration,
  hour-by-hour profile, leave-one-out, visual inspection (T03 5.2 to 5.5; `flarestack/vet.py`).
- 5.11 Reproducibility: fixed random stream per star; a re-run gives identical scores (flarestack README;
  T09 5.3, 14 stars recomputed).

## 6. Results

- 6.1 What flare stars do after large flares (the background for everything else). Median excess across 2,161
  TESS stars: +1,730 ppm at 0.5 to 2 h, +848 at 2 to 4 h, +490 at 3 to 8 h, +118 at 8 to 12 h; in 85% of stars
  it is larger after larger flares (T02 5.1). Kepler: about +0.04% out to 8 h (T05 5.4). The numbers in README
  "Where it stands" (+0.15%, +0.07%, +0.04% for 3,496 stars) are the later version; use one set and cite its
  printout. GJ 1243 as the worked example: +0.214%, +0.070%, +0.015%, no plateau (T01 5).
- 6.2 Sensitivity. Table of recovery fractions from T09 5.3 (TESS, 1,999 and 1,622 stars) and T05 5.5 (Kepler,
  1,847 stars). Headline: 0.2% for 3 h recovered in 945 of 1,999 TESS stars; 0.05% for 6 h in 636 of 1,847
  Kepler stars; nothing shorter than 2 h (TESS) or 2.5 h (Kepler) is recoverable.
- 6.3 The search. TESS: 33 stars above threshold; 13 fail on flare size, 10 have too few flares, 5 are not
  level, 3 not repeatable, 2 pass (T09 5.3). Kepler: 16 above threshold; 6 fail on flare size, 5 are not level, 1 is
  not repeatable, 1 has too few flares, 1 is tied to rotation, 2 pass (T05 5.5). Distribution of scores against the null: TESS medians and percentiles from T02 5.2 and
  T08 5.2 (to be taken from the final printout `flarestack/search_tess_all_data.txt`).
- 6.4 Stars that pass and are explained by vetting. TIC 420113351: declines from +0.67% to zero over 5 h;
  smaller flares 8.2σ below a plateau of the flagged size (T09 5.4). KIC 6290811: excess rises with flare
  energy, +157 to +684 ppm (T05 5.3). Earlier passes that did not survive more data: TIC 270491761, TIC
  159510452 (T06 5.8; T09 5.3). The two pulsators removed by the temperature cut (T05 5.3, 5.4).
- 6.5 Stability of the statistic. With a third more data, one star in eleven moved by more than 2 in the short
  window and one in six in the long window; one null score moved from −0.45 to 6.17 (T08 5.2). This is a result
  of the paper and sets how a flagged star should be read.
- 6.6 The two unexplained stars.
  - TIC 176980970: M dwarf, 0.42 R☉, 3,257 K, 81.6 pc, rotation 0.61 d (README table). Score 7.92 against 6.67;
    0.126% until 7.5 h; level ratio 0.69; halves by size 0.123 and 0.152%, by date 0.096 and 0.169%; score in
    the short window −0.92 (T03 5.1). Hour by hour after the 14 largest flares: +1,303, +1,356, +1,596, +1,497
    ppm in hours 3 to 7, then +85, −366 (T03 5.3). Inverted test: 1 dip for 79 flares (T07 5.8). Three large
    flares not used by the search: +2,838 ± 902 ppm (T03 5.5). Its excess is not unusual in size, above 63 to
    76% of stars; only the shape was flagged (T03 5.6).
  - KIC 6219880: 1.25 R☉, 5,965 K, 588 pc, rotation 6.6 d (README table); not an M dwarf. Score 6.1 against
    6.0; 0.017% until 5 h; +319, +228, +173, +233 ppm in hours 1 to 5, then +4, +21, +49, +23; halves 164 and
    89 ppm by size, 111 and 151 by date; all 15 listed flares used, so no smaller flares remain for vetting;
    ordinary by eye (T05 5.4).

## 7. Natural explanations, one by one (model: Boyajian and others, section 3)

Each item: what it predicts, what we measured, verdict in one of three words: excluded, not excluded, not
tested.

- 7.1 Instrument and processing. Excess seen in a second processing of the same sectors (T06 5.3); inverted
  test clean; fixed random streams. Not tested: scattered light and pointing systematics at flare times (there
  is no reason they would align with flares; say so).
- 7.2 Chance. The threshold is above every null score of the run, but the null maximum itself moved by 0.65
  with more data, and the end time and the flare class are chosen on the same data (T08 5.2; T11 5.4). Not
  excluded. Give the look-elsewhere count honestly: 3,846 testable stars, two window sets.
- 7.3 Gradual decay that happens to look level. TIC 176980970: a plateau ending at 7.5 h gives χ² = 5.1
  against 15.1 for an exponential fade with a free half-life over 18 points (T11 5.4); decline across the
  second half 0.22 of the height, 0.3σ (T09 5.5). But in bins of equivalent duration the excess is −856, −144,
  +579, +573, +2,218 ppm, and "switch" and "power law" fit about equally, 88.1 against 92.9 (T03 5.4). Verdict:
  not excluded; 12 to 15 flares cannot separate a threshold from a steady rise.
- 7.4 Rotation. Period 14.68 h, stable to 0.3% over 79 stretches; half a rotation is 7.34 to 7.37 h and the
  excess ends between 7 and 8 h (T11 5.1). A bright region rotating out of view predicts a different duration
  after each flare; the stack prefers one duration (χ² 5.1 against 10.3 to 16.3), and the 8 flares for which
  such a region would be gone before 5.25 h still show +0.17 ± 0.06% at 5.25 to 7.5 h (README, 24 November;
  T11 5.3, 5.4). Verdict: the simple version is disfavoured at about 2.9σ; the coincidence in time stays
  unexplained. Do not report the excess one rotation later as support for anything (+0.05 ± 0.03%, not
  settled).
- 7.5 Sympathetic or unresolved later flares inside the window. To check in the second sitting whether the
  notes cover this; if not, it is listed as not tested.
- 7.6 Circumstellar material. Steady 12 µm flux 3.1% above the median of 546 similar dwarfs, where the spread
  is 4.5%: no excess (T10 5.4).
- 7.7 For KIC 6219880: the tail of ordinary flares on a Sun-like star at the threshold of the search. The
  simplest reading; cannot be vetted further with 15 flares (T05 5.4).

## 8. Discussion

- 8.1 What the search rules out, in the paper's own terms: among 1,999 TESS and 1,847 Kepler stars no star
  shows a plateau that passes the checks and the vetting, apart from the two above; with the recovery
  fractions of 6.2 this limits plateaus of 0.2% or more lasting 3 h or more to (number to be worked out in the
  second sitting from the recovery table: an upper limit on the fraction of flare stars with such a
  response). It does not limit shorter responses, responses without a change of projected area, or swarms
  that are not in front of the star.
- 8.2 If read as a swarm, what the numbers would mean. Clearly marked as conditional.
  - Covering fraction f = 0.13% and 0.017%; projected area f·πR² = 3.5 × 10⁸ and 4.0 × 10⁸ km² (README, "How
    much swarm").
  - Distance: the plateau length bounds the distance only if the collectors wait for the CME: within 81 and 54
    million km for 3,000 km/s (README table). Three rules that give a long plateau: CME passage, several rings
    with a common rule, a fixed time (README, table of rules, after the correction of 27 November).
  - Equilibrium temperature of a flat plate T = T★ (R★/r)^½ / 2^¼: 1,000 K at 2.2 and 21.8 million km; 600 K at
    6.1 and 60.6; 300 K at 24.5 and 242 (README table). No upper temperature is imposed: 1,000 K is a mark, not
    a limit of physics.
  - Probability that a belt is seen in transit, R★/d: 13% at 2.2 million km, 1.5% at 20 million km (README,
    closer-swarm table).
  - Assumptions, as a numbered list (page section "What we assume", ten points; README, 27 November).
- 8.3 The infrared test. Predicted drop during the plateau for an isotropic swarm: up to 1.2% at 4.6 µm and 2
  to 17% at 8 to 12 µm for TIC 176980970; 1 to 10% for KIC 6219880; an ordinary flare tail adds about 0.01%;
  an edge-on belt gives about 30 times less (T10 5.10). Existing records cannot test it: 2 of 280 large flares
  have a WISE exposure within 8 h, single exposures are good to 1.5 to 4% (T10 5.1, 5.3). Steady 12 µm level
  disfavours 300 K collectors (17% predicted, 3.7 spreads), leaves 600 K open and is silent on 1,000 K
  (T10 5.4).
- 8.4 What would decide. About 50 large flares per star, 14 in hand, 4.4 to 6.4 more years of TESS coverage,
  and TESS does not observe TIC 176980970 in sectors 99 to 120 (README, 24 November). Two-colour photometry:
  uncovered photosphere has the star's colour, a hot flare tail is +1.0 to +2.4% in the blue for +0.15% in the
  red (README, "A telescope for one star"). KIC 6219880: the plateau of 0.017% is beyond TESS.
- 8.5 Arguments against the reaction itself, briefly (README, "Against"): energetic protons cannot be dodged;
  builders at a flare star may simply build for it; protection that leaves the area unchanged is invisible to
  this test.

## 9. Limits of this work

- The threshold is empirical; no false-alarm probability is given.
- The statistic is unstable at 12 to 15 flares (6.5).
- Flare class, window set and end time are chosen per star on the same data.
- The "level" check compares only two halves and passed a declining star (T09 5.4); a stricter check halves
  the sensitivity and was not adopted (T09 5.5).
- The test of how often a fading tail passes all checks by chance has not been run (README, 24 November,
  "What follows"). A referee will ask for it. See "Open before writing" below.
- Kepler flares come from a published list; TESS flares from our own finder: two different samples.
- Stellar parameters from catalogues; no spectroscopy; binarity and contamination of the aperture not
  examined for the two stars (TESS pixels are 21 arcseconds).
- The author is not a professional astronomer; analysis and text were made with an AI assistant. Independent
  reproduction is invited.

## 10. Data and code

- Repository: github.com/lchachurski/spotting-a-dyson-swarm (MIT for code, CC BY 4.0 for text); a Zenodo
  snapshot with a DOI before submission.
- Tables to release with the paper: per-star search tables (`flarestack/out_v3/stage2.csv`, Kepler
  equivalent), the list of stars left out, the injection tables.
- Data sources: MAST (TESS, Kepler), IRSA (WISE, NEOWISE), Gaia, VizieR; the standard acknowledgement texts
  for each, to be copied from the missions' pages in the second sitting.
- Software to cite: to be listed from the imports of `flarestack/*.py`.

## Figures

| No. | What it shows | Source of the data |
|---|---|---|
| 1 | Sketch of the prediction: stacked light curve for a decay alone and for decay plus plateau, with the three signatures marked | drawn, no data |
| 2 | The pipeline as a flow chart with the count of stars after each cut, TESS and Kepler side by side | T09 5.3, T05 5.5 |
| 3 | The method on one ordinary star (GJ 1243): single flares, the unscaled stack, the fitted decay, the null stacks | T01; `flarestack/out*/` |
| 4 | Sensitivity: recovery fraction against plateau height, one curve per duration, TESS and Kepler panels | T09 5.3, T05 5.5 |
| 5 | Scores of all stars against the null distribution, with the threshold and the stars that pass marked | `search_tess_all_data.txt`, `search_kepler_without_hot.txt` |
| 6 | TIC 176980970: stacked excess hour by hour for the 14 largest, 17 middle and 25 smallest flares; inset with the fitted shapes of T11 5.4 | T03 5.3, T11 5.4 |
| 7 | KIC 6219880: the same for its 15 flares, with two or three single flares | T05 5.4 |
| 8 (optional) | Predicted mid-infrared light curve through a flare for a swarm, a flare tail and dust, marked as prediction | T10 5.10 |

Tables: (1) target catalogues and sample counts; (2) recovery fractions; (3) the stars above threshold and
what removed them; (4) the two stars: parameters and measured quantities.

## Open before writing (for the owner to see; nothing here was decided for them)

1. **The chance test for fading tails** (item in section 9). It needs only saved records and is the most
   likely first question of a reader. Recommendation: run it at the start of the second sitting; if it shows
   that fading tails pass often, section 6.6 and the summary change. Not sized yet.
2. **Which afterglow numbers to quote** in 6.1 (T02's 2,161 stars or the later 3,496).
3. **KIC 6219880 in or out of the title and abstract.** It is at the threshold (6.1 against 6.0) and is not a
   red dwarf. Recommendation: in the paper, named second, described as marginal.
4. **Section 2.3** uses Starlink and Solar Orbiter as motivation in three sentences. Some readers will find a
   company name out of place in an astro-ph paper; the spacecraft examples alone would do.
5. Things to verify from the code, not from the notes, before any formula is printed: the detection statistic
   (5.6), the data products of the full-frame curves (4.2), software versions (10).
