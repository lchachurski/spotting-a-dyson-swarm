# Test 03: four patches of sky away from the Milky Way

| | |
|---|---|
| Idea | 3, colour cutoff |
| Status | done for four patches, with a second look at the five highest stars; two more patches (`cap4`, `cap5`) are being read |
| Dates | 17 November 2026 (11:32 to 22:17) reading and search; 18 November 2026 (08:41 to 09:06) second look |
| Data | SPHEREx spectral images of detectors 1 and 2 (0.75 to 1.65 micrometres), collections `spherex_dr1` and `spherex_qr3`, for four circles on the sky (section 3): 22,184 images read. Stars: the 238,837 Gaia DR3 stars in the circles with red magnitude 10.5 to 14.2. For the second look: Gaia DR3's variability tables and TESS pixel cutouts of three stars |
| Cost | expected: 559 GB to read for these four patches; for all six, about 900 GB and 13 hours; no money. Real: 625 GB read in 10.2 hours of reading (the third patch ran at a third of the speed, in the evening); tables 2.5 GB kept, not in git; search and fake cliffs 3 to 4 minutes per patch; TESS cutouts 91 MB; no money. Two of the six patches did not start: the Gaia archive ended their star-list jobs as ABORTED |
| Tool | `cutoff/run_patch.sh` (lists, reading, table, search and fake cliffs in one go), `cutoff/patch.py` version 1, `cutoff/extra/search3.py`, `cutoff/extra/fake_cliffs3.py`, `cutoff/extra/changers.py`, all unchanged since [test 02](test-02-kepler-field.md). New for the second look: `cutoff/extra/look_images.py`, `cutoff/extra/eclipse_check.py` |
| Result in one line | 172,546 more clean stars judged (341,508 with the Kepler field). Five stars score above the bars that the Kepler field had set. None is a cliff: three are eclipsing pairs of stars that SPHEREx happened to photograph during an eclipse, one is a star just under the brightness limit with two low single images, one is an ordinary hot star. Where no such star sits at the top of the list, a sharp cliff hiding 20% of the light would have been found in 93 to 100% of the stars. **Corrected on 20 November ([test 08](test-08-the-scatter-rule-and-deep-cliffs.md)): the shares for cliffs hiding 15% and 20% were too high for the search as it stood; a rule threw such stars out before they were judged.** |

## 1. Question

Does any star in four patches of sky away from the Milky Way carry a cliff in its spectrum? And does the search
behave there as it did in the Kepler field: the same spread of scores, the same false alarms?

## 2. What each reading predicts

As in [test 01](test-01-spherex-pilot-45-stars.md), section 2, and [test 02](test-02-kepler-field.md), section 2.
Added here, for telling a cliff from a brief event in the star:

- A swarm that is always there lowers **every** image bluer than the cutoff, at every visit.
- A brief event (an eclipse, a passing clump) lowers only the images taken during it. SPHEREx photographs
  neighbouring wavelengths minutes apart, so a brief event is written into the spectrum as a notch a few steps
  wide, not as a cliff (*Worked out*).
- Two stars circling each other give two eclipses per turn, of different depth, repeating exactly. A star with
  such a record in another telescope's data, whose SPHEREx dimmings fall on the predicted eclipses, is explained.

## 3. Data

The patches were chosen away from the Milky Way, where stars are less crowded. Their circles do not overlap; no
star is in two of them (checked).

| | north | mid | cap2 | cap3 |
|---|---|---|---|---|
| Centre (RA, Dec), degrees | 195, +10 | 240, +15 | 195, +34 | 170, +22 |
| Radius, degrees | 12 | 8 | 12 | 12 |
| Area, square degrees | 451 | 201 | 451 | 451 |
| Stars in the list | 64,714 | 53,146 | 59,280 | 61,697 |
| Images listed | 6,356 | 3,428 | 6,846 | 5,561 |
| Images read | 6,356 | 3,428 | 6,839 | 5,561 |
| Read, GB | 178.1 | 97.2 | 193.7 | 156.2 |
| Reading time, hours | 2.2 | 1.1 | 5.3 | 1.6 |
| Measurements | 7,810,995 | 6,764,992 | 7,774,337 | 6,450,912 |

Together: 1,553 square degrees (3.8% of the sky), 238,837 stars, 22,184 images, 625.2 GB, 28,801,236
measurements. Seven images of `cap2` timed out and were not read. The images were taken between 24 April 2025
and 5 September 2026.

For the second look:

- Gaia DR3 tables `gaia_source`, `vari_summary`, `vari_classifier_result` and `vari_eclipsing_binary`, asked for
  the three stars by their numbers.
- TESS: pixel cutouts of 11 x 11 pixels around three stars from the TESS archive (ten sectors in all, 91 MB).

## 4. Method

Reading and search as in [test 02](test-02-kepler-field.md), section 4, with the same code. Each patch gets its
own look-alike groups and its own bars.

**Which stars get a second look.** In its own patch no star can clear the bar, because the bar is the highest
score plus half a point. The bars of the Kepler field were fixed before these patches were read: 8.6, 6.7, 6.3
and 6.8 for the four zones of cutoffs. A star here that scores above the Kepler bar of its zone gets a second
look. That is not yet a candidate: test 02 showed that the instrument and the stars themselves give high scores.

**The second look**, star by star:

1. `extra/look.py`: the spectrum in steps of 0.05 micrometres. A cliff lowers everything bluer than the cutoff;
   a notch lowers one step.
2. `extra/look_images.py` (new): the single images around the suspect wavelength, in order of time, each against
   the star's own smooth curve. Its last column is the check that a low image is the star's doing and not the
   image's: the other stars on the same image (5 mJy and more), each against its own images at the same
   wavelength on other days.
3. Gaia DR3: is the star flagged as variable, and as what.
4. `extra/eclipse_check.py` (new): from TESS cutouts, the star's brightness record; the period is refined by
   folding the record so that the eclipses line up. Every SPHEREx image the search kept is then placed on that
   fold (its time moved to the centre of the solar system, as TESS times are). Printed side by side: what TESS
   saw at that point of the orbit, and what SPHEREx measured.

## 5. Results

### 5.1 The search, patch by patch

| | north | mid | cap2 | cap3 |
|---|---|---|---|---|
| With enough good images to scan | 61,874 | 50,372 | 56,588 | 59,247 |
| Bright and steady enough (6 to 110 mJy) | 55,086 | 45,613 | 52,475 | 51,663 |
| Clean (not crowded) | 46,364 | 38,413 | 44,256 | 43,629 |
| Set aside because they changed between visits | 32 | 33 | 30 | 21 |
| Judged | 46,332 | 38,380 | 44,226 | 43,608 |
| Uncertainty of a cliff in one star, median | 1.5% | 1.5% | 1.4% | 1.6% |
| Score: median | 1.7 | 1.7 | 1.7 | 1.7 |
| Score: 99% of stars below | 3.4 | 3.5 | 3.4 | 3.4 |
| Score: 99.9% of stars below | 4.7 | 4.7 | 4.5 | 4.4 |
| Highest score | 8.7 | 10.7 | 8.4 | 8.2 |
| Stars at or above 4, 5, 6, 7, 8 | 137, 32, 11, 5, 1 | 114, 27, 9, 5, 1 | 106, 26, 7, 5, 1 | 110, 22, 7, 3, 2 |

Judged in the four patches: 172,546 stars. The bulk of the scores is the same as in the Kepler field (median 1.7,
99% below 3.4, 99.9% below 4.2).

Highest score in each zone of cutoffs (the patch's own bar is half a point above it), next to the Kepler field:

| Zone, micrometres | Kepler | north | mid | cap2 | cap3 |
|---|---|---|---|---|---|
| 0.82 to 0.92 | 8.1 | **8.7** | 7.3 | 8.4 | 7.3 |
| 0.92 to 1.04 | 6.2 | 4.4 | 4.8 | 4.2 | 4.6 |
| 1.15 to 1.35 | 5.8 | 6.1 | **10.7** | 5.6 | **8.2** (two stars) |
| 1.35 to 1.57 | 6.3 | 5.5 | **7.2** | 5.8 | **8.2** |

Bold: above the Kepler field's bar for that zone. Five stars are behind the bold numbers.

### 5.2 The five stars, and what each turned out to be

| | Gaia DR3 | Patch | Brightness | Score | Apparent cliff | What it is |
|---|---|---|---|---|---|---|
| A | 1204320619485392384 | mid | 23 mJy, Sun-like | 10.7 at 1.20 um | 21.0 +- 1.5% | an eclipsing pair of stars, period 7.28 days |
| B | 3982980974697858048 | cap3 | 33 mJy, Sun-like | 8.2 at 1.34 um | 26.2 +- 3.0% | an eclipsing pair of stars, period 7.11 days |
| C | 3992212165087337472 | cap3 | 66 mJy, a little hotter than the Sun | 8.2 at 1.17 um | 16.4 +- 2.0% | an eclipsing pair of stars, period 5.45 days |
| D | 4463731133886564864 | mid | 107 mJy, Sun-like | 7.2 at 1.43 um | 12.9 +- 1.5% | two low single images of a star just under the brightness limit |
| E | 3700649753307008256 | north | 12 mJy, hot | 8.7 at 0.86 um | 7.9 +- 0.8% | an ordinary hot star; the feature is hydrogen in its own atmosphere |

**Stars A, B and C: notches, not cliffs.** In steps of 0.05 micrometres the spectra of A and B are smooth except
for one low step: A is at 0.88 of its usual brightness from 1.15 to 1.20 micrometres, B at 0.73 from 1.25 to
1.30. Everything bluer is normal. In C the low exposures are too few to show in steps. The single images show
why (*Known*, from our table):

- A: four exposures within six and a half minutes on MJD 60868.96 are 26 to 31% low; the next exposures, 21
  hours later, are normal; two exposures on MJD 60872.57 are 31 and 33% low.
- B: four exposures on MJD 60791.45 are 23 to 26% low; four on MJD 60816.39 are 26 to 29% low; exposures 2.3 and
  6.5 days after the first event are normal, and each of them fell within three pixels of a spot on the detector
  where a low exposure had fallen. So the detector is not the cause.
- C: three exposures on MJD 61009.07 are 24, 18 and 16% low; exposures 16 hours later are normal.

The star keeps its shape in the low exposures. On the same exposures 800 to 2,300 other stars sit within 0.6%
of their brightness on other days. So the stars themselves dimmed, for less than a day.

**They are eclipsing pairs.** TESS watched all three for months, years before SPHEREx. Its record of each shows
two eclipses per turn, of different depth, repeating exactly (*Known*, from the TESS cutouts):

| | A | B | C |
|---|---|---|---|
| TESS sectors | 24, 25, 51, 78 | 22, 45, 46, 72 | 22, 49 |
| Period, days | 7.28367 | 7.10673 | 5.44794 |
| Deeper eclipse | 35.9%, about 6 hours | 37.7%, about 5 hours | 19.1%, about 6 hours |
| Other eclipse | 31.3%, at 0.506 of the period | 26.3%, at 0.501 | 11.9%, at 0.501 |
| Turns between the last TESS point and SPHEREx | 86 | 100 | 238 |
| SPHEREx images inside an eclipse by TESS's clock | 11, median 28.6% low | 7, median 26.4% low | 13, median 5.8% low |
| All other SPHEREx images | 66, median +0.1%, lowest -6.1% | 66, median +0.2%, lowest -5.0% | 67, median +0.6%, lowest -7.8% |

Every low SPHEREx image falls inside an eclipse predicted from TESS, and at the depth TESS saw:

| Star | SPHEREx image, MJD | Micrometres | Point of the orbit | TESS saw there | SPHEREx measured |
|---|---|---|---|---|---|
| A | 60868.9639 | 1.112 | 0.509 | -30.2% | -29.6% |
| A | 60868.9654 | 1.138 | 0.509 | -30.1% | -31.3% |
| A | 60868.9669 | 1.166 | 0.509 | -29.9% | -28.6% |
| A | 60868.9684 | 1.193 | 0.510 | -29.6% | -26.3% |
| A | 60872.5680 | 1.311 | 0.004 | -33.0% | -30.9% |
| A | 60872.5695 | 1.342 | 0.004 | -32.2% | -33.1% |
| A | 61236.7910 | 1.434 | 0.009 | -19.0% | -18.8% |
| A | 61236.7925 | 1.468 | 0.009 | -18.1% | -19.4% |
| A | 61236.7940 | 1.504 | 0.010 | -17.8% | -22.0% |
| A | 61273.0468 | 1.336 | 0.986 | -9.0% | -8.1% |
| A | 61273.1147 | 1.368 | 0.996 | -32.0% | -32.0% |
| B | 60791.4529 | 1.208 | 0.497 | -23.0% | -24.2% |
| B | 60791.4559 | 1.266 | 0.497 | -24.0% | -22.9% |
| B | 60791.4574 | 1.296 | 0.497 | -24.3% | -26.4% |
| B | 60816.3904 | 1.236 | 0.005 | -28.2% | -28.3% |
| B | 60816.3919 | 1.266 | 0.006 | -27.3% | -27.3% |
| B | 60816.3934 | 1.296 | 0.006 | -26.9% | -29.2% |
| B | 60816.3948 | 1.327 | 0.006 | -26.0% | -26.2% |
| C | 61009.0667 | 1.108 | 0.008 | -18.2% | -24.3% |
| C | 61009.0681 | 1.134 | 0.008 | -18.1% | -17.9% |
| C | 61009.0696 | 1.161 | 0.009 | -18.1% | -15.6% |

For C the table leaves out ten images in the shallow parts of an eclipse, where TESS saw 3 to 7% and SPHEREx
measured +2 to -9%. One image of B was dropped by the search's rules and is not listed.

What Gaia DR3 says of them (*Known*):

- A: flagged variable, classified as an eclipsing binary (score 0.84). Its listed period, 1.82081 days, is a
  quarter of the period TESS shows.
- B: flagged variable, but put in a class of pulsating stars (score 0.70). Gaia's own 24 brightness points span
  0.03 magnitudes: it never caught an eclipse.
- C: no variability flag. Its speed along the line of sight swings by 133 km/s over 11 measurements, which is
  what a close pair does.

Whether B and C are listed as eclipsing pairs in other catalogues we could not check: SIMBAD and VizieR answered
"page unavailable" on 18 November, and the variable star index of the AAVSO sits behind a browser check.

**Why an eclipse scored as a cliff** (*Worked out*). The fit has two steps to play with: one at the join of the
detectors (1.10 to 1.13 micrometres), free for every star, and one at the trial cutoff. Together they can lower
the stretch between them by itself. The eclipse images of A, B and C all fall in such a stretch, between 1.11
and 1.34 micrometres. The search has no rule against a star that dims for a few hours.

**A by-product.** SPHEREx and TESS agree on the depth of these eclipses within about two percentage points,
between 1.1 and 1.5 micrometres against TESS's 0.6 to 1.0. That is a check of our brightness measurements on
single images, and it is what two stars of similar temperature give.

**Star D.** Two single exposures are 10% low: MJD 60880.5178 at 1.376 micrometres and MJD 61245.9577 at 1.423.
The exposure two minutes after each is normal, and 3,000 other stars on the two low exposures are normal. No
star dims for two minutes, so these are faults of single measurements. The star, at 107 mJy, sits just under the
search's limit of 110 mJy, above which the detector overflows; in its middle visit all seven images of this
stretch were thrown out for flagged pixels. Its spectrum in steps falls smoothly. Three of the twelve stars at or
above 5 in the reddest zone are brighter than 90 mJy, against 2.7% of all judged stars: the limit of 110 mJy is
too generous. What exactly lowers a single exposure is a *Guess*: the brightest pixel close to overflow.

**Star E.** In the four patches 308 judged stars have a Gaia colour BP-RP below 0.25: hot stars, 0.2% of all.
Their apparent cliff at 0.86 micrometres has a middle value of +4.0 to +5.5% by patch, against -0.1 to -0.3% for
the other stars of their colour group, which reaches as red as BP-RP 0.7. Of the 83 stars at or above 5 in the
bluest zone, 81 are such hot stars. E's 7.9% is like the eighteen other hot stars among its patch's 25 highest
(6.3 to 10.8%); its score is the highest because its uncertainty is the smallest. So the feature belongs to hot stars as
a family: crowded hydrogen lines bluer than 0.87 micrometres (*Guess* for the cause, as in test 02). The colour
groups are too coarse to give hot stars look-alikes of their own.

### 5.3 What the search would have found

Share of 3,000 real stars per patch in which a sharp fake cliff clears the patch's own bars
(`extra/fake_cliffs3.py`, as in test 02):

| Hidden | Patch | 0.90 um | 0.98 um | 1.20 um | 1.30 um | 1.45 um |
|---|---|---|---|---|---|---|
| 20% | Kepler | 73% | 95% | 99% | 99% | 96% |
| 20% | north | 93% | 100% | 100% | 100% | 97% |
| 20% | cap2 | 96% | 100% | 100% | 100% | 99% |
| 20% | mid | 99% | 100% | 74% | 62% | 95% |
| 20% | cap3 | 95% | 100% | 93% | 93% | 88% |
| 15% | Kepler | 43% | 79% | 94% | 93% | 83% |
| 15% | north | 66% | 99% | 93% | 89% | 88% |
| 15% | cap2 | 75% | 99% | 98% | 98% | 94% |
| 15% | mid | 86% | 99% | 19% | 5% | 61% |
| 15% | cap3 | 77% | 98% | 62% | 51% | 37% |
| 10% | Kepler | 9% | 31% | 44% | 44% | 22% |
| 10% | north | 12% | 81% | 36% | 21% | 23% |
| 10% | cap2 | 18% | 83% | 65% | 55% | 33% |
| 10% | mid | 31% | 80% | 0% | 0% | 4% |
| 10% | cap3 | 24% | 73% | 4% | 1% | 0% |
| 8% | north | 2% | 54% | 9% | 3% | 4% |
| 8% | cap2 | 4% | 57% | 28% | 17% | 6% |
| 8% | mid | 9% | 52% | 0% | 0% | 0% |
| 8% | cap3 | 7% | 44% | 0% | 0% | 0% |

- Near 0.98 micrometres the new patches do much better than the Kepler field (bar 5.0 to 5.3 against 6.7): a
  cliff hiding 10% is found in 73 to 83% of stars, one hiding 8% in about half.
- In `mid` and `cap3` the red zones are held down by stars A to D. The bar of a zone is the highest real score
  plus half a point, so one eclipsing pair at the top blinds that zone for the whole patch. Without A to D the
  highest scores there would be 5.0 to 5.4 (from the list of each star's best cutoff). The search has not been
  run again without them, so the numbers above stand as measured.

### 5.4 Changes between visits

| | north | mid | cap2 | cap3 |
|---|---|---|---|---|
| Changed by 3% or more in either detector, set aside | 32 | 33 | 30 | 21 |
| Detector 1 (bluer than 1.1 um) changed by 4% or more | 21 | 22 | 22 | 9 |
| Detector 2 changed by 4% or more | 6 | 7 | 7 | 3 |
| Detector 1 changed, detector 2 held still | 2 | 3 | 3 | 0 |
| The mirror case | 0 | 0 | 1 | 0 |
| The same two rows after taking off the middle level of all stars (`extra/changers.py`) | 2 and 0 | 5 and 0 | 1 and 1 | 0 and 0 |

- Eight stars changed in the bluer detector alone and one in the redder alone, among about 172,000 clean stars
  with two visits or more. The Kepler field had 51 and 11 among about 169,000. Why the Kepler field has six times more is not known; crowding near the Milky Way
  is a *Guess*.
- The middle level of all stars falls over the fourteen months here too: by 0.2 to 0.5% in detector 1 and by 0.1
  to 0.4% in detector 2. Test 02 found 0.6% a year in detector 1.
- None of the nine stars has been looked at one by one.

### 5.5 The machine

Every ten-minute line of the four logs ends in "OK": no heat warning, memory free 40 to 57%, disk free 51 to 55
GB, our jobs under one processor core. The Mac ran on battery from 11:53 to the end and fell to 28%. Reading
speed was 22 to 28 MB/s for three patches and 10 MB/s for `cap2`, which ran from 15:13 to 20:30 with seven
time-outs. The lid was closed at 22:45, after the queue had ended.

## 6. What it rules out, and what it cannot

- For the 90,558 clean stars of `north` and `cap2`: no sharp cliff hiding 20% of the star's light at the five
  cutoffs tried, 0.90 to 1.45 micrometres (found in 93 to 100% of the test stars), and probably none hiding 15%
  from 0.98 micrometres on (88 to 99%).
- For the 81,988 clean stars of `mid` and `cap3`: the same at 0.90 and 0.98 micrometres. Redder than the gap
  the statement is weaker until the search is run again without the eclipsing pairs: 62 to 95% at 20%.
- Near 0.98 micrometres, in all four patches: probably no sharp cliff hiding 10% (73 to 83%).
- **Still blind from 1.04 to 1.15 micrometres**, where silicon's cutoff sits, and still weak for an edge shaped
  like real silicon (test 02, 5.3). Neither was worked on here.
- **For hot stars, a cliff near 0.86 micrometres below about 10% cannot be told from the stars' own hydrogen
  feature.** Both readings predict the same there: not settled by this search.
- Not tested: stars brighter than 110 mJy or fainter than 6 mJy, crowded stars (32,175 dropped), and the 116
  stars set aside for changing between visits.
- The five highest stars are explained. That does not make the rest of the list clean: only these five were
  looked at one by one.

## 7. Open points

- Three rules the search lacks, all shown by this test: set aside (and list) stars with a brief dimming, that
  is several exposures in a row low while the same wavelengths are normal on other days; give hot stars a group
  of their own; lower the brightness limit to about 90 mJy. Then judge all five patches again. Changing rules
  after seeing the results is only fair if they are general and the fake cliffs are run again; that is the plan.
- The nine stars that changed in one detector alone (5.4), and the 51 of the Kepler field: not looked at.
- `cap4` (RA 220, Dec +22) and `cap5` (RA 170, Dec -2) were started again on 18 November at 08:52.
- Seven images of `cap2` are unread.
- Whether B and C are known eclipsing pairs in other catalogues.
- A list of stars that dim briefly in SPHEREx images is a by-product nobody asked for: mostly eclipsing pairs,
  but it is also where a passing clump of anything would show. Not started.

## 8. How to reproduce

    cd cutoff
    sh run_patch.sh north 195.0 10.0 12.0        # lists, reading (178 GB), table, search, fake cliffs
    sh run_patch.sh mid   240.0 15.0  8.0
    sh run_patch.sh cap2  195.0 34.0 12.0
    sh run_patch.sh cap3  170.0 22.0 12.0
    PY=../flarestack/.venv/bin/python
    $PY extra/changers.py north                                        # and mid, cap2, cap3
    $PY extra/look.py mid 1204320619485392384 4463731133886564864      # spectrum in steps
    $PY extra/look_images.py mid 1204320619485392384 1.10 1.36         # single images, and the other stars on them
    $PY extra/look_images.py cap3 3982980974697858048 1.18 1.34
    $PY extra/look_images.py cap3 3992212165087337472 1.10 1.20
    $PY extra/look_images.py mid 4463731133886564864 1.36 1.46

The TESS cutouts, one per sector (the sectors of a position come from `.../tesscut/api/v0.1/sector?ra=..&dec=..&radius=0m`):

    curl -L -o cut.zip "https://mast.stsci.edu/tesscut/api/v0.1/astrocut?ra=163.037965&dec=17.688837&y=11&x=11&units=px&sector=45"
    $PY -I extra/eclipse_check.py cap3 3982980974697858048 7.107  <cutouts of sectors 22, 45, 46, 72>
    $PY -I extra/eclipse_check.py cap3 3992212165087337472 5.4478 <cutouts of sectors 22, 49>      # RA 168.540119, Dec 23.436605
    $PY -I extra/eclipse_check.py mid  1204320619485392384 7.285  <cutouts of sectors 24, 25, 51, 78>  # RA 239.836759, Dec 20.598062

The printouts of the searches are `cutoff/search_<patch>.txt` and `cutoff/fake_cliffs_<patch>.txt`; the 2,000
highest stars of each patch are in `cutoff/out_patch_<patch>/search3.csv`. The Mac must stay awake: lid open.

## 9. Corrections and changes

- **20 Nov, [test 08](test-08-the-scatter-rule-and-deep-cliffs.md).** The shares given in this note for cliffs hiding 15% and 20% of the light were too
  high. A faked star was never put through the rule "scatter up to 4%", which is measured around a curve
  without a cliff, and a star with a deep cliff fails it. The numbers were not worked out again for the
  search of this test. For the search as it stood in test 07: 15% hidden was found in 63 to 88% of the stars
  of the six patches from 0.90 to 1.30 micrometres (printed there: 92 to 98%) and 20% in 28 to 47% (printed:
  96 to 100%); in the Kepler field 47 to 70% and 21 to 50%. For 10% and less nothing changes. With rule 9 of
  test 08 the printed numbers hold again to within a few points.
- 17 November, 11:40, report: "roughly 900 GB for all six, about 13 hours". Four patches were read, 625 GB in
  10.2 hours of reading; `cap4` and `cap5` did not start because the Gaia archive aborted their star lists.
- The star lists estimate 25 MB per image; the reading counted 28 MB per image, 12% more.
- 18 November, during the second look: the first version of the "other stars" check in `look_images.py` was too
  slow to finish and was rewritten; no number came from the first version.
- Two look-ups of 18 November (TESS sectors and the AAVSO index) were first sent with a malformed position and
  returned nothing. The TESS look-up was repeated correctly; the AAVSO index then answered with a browser check.

## 10. Sources

- [IRSA, SPHEREx](https://irsa.ipac.caltech.edu/Missions/spherex.html): the images.
- [Gaia archive](https://gea.esac.esa.int/archive/): the star lists and the variability tables (Gaia DR3).
- [TESScut at MAST](https://mast.stsci.edu/tesscut/): the TESS pixel cutouts.
