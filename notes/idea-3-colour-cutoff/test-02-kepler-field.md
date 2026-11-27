# Test 02: every star in reach in the Kepler field

| | |
|---|---|
| Idea | 3, colour cutoff |
| Status | done; second looks at single stars not done |
| Dates | 16 November 2026 (18:17) to 17 November 2026 (11:25) |
| Data | SPHEREx spectral images of detectors 1 and 2 (0.75 to 1.65 micrometres), collections `spherex_dr1` and `spherex_qr3`, for a circle of 8.5 degrees radius around RA 290.667, Dec +44.5: 4,200 images. Stars: the 310,011 Gaia DR3 stars in that circle with red magnitude 10.5 to 14.2 |
| Cost | expected: 106 GB read, about 2.6 hours at the speed of the first minutes; no money. Real: 115 GB read in about 4 hours of reading spread over 17 hours (the Mac's network slowed when it went on battery, then the Mac slept from 21:54 to 06:55); table 1.8 GB kept; searches 5 to 8 minutes each; no money |
| Tool | `cutoff/patch.py` version 1 (reading and measuring), `cutoff/extra/search2.py` (rules for single images), `cutoff/extra/search3.py` (search against look-alikes), `cutoff/extra/fake_cliffs3.py` |
| Result in one line | 168,962 clean stars judged against stars of their own colour: none clears the bar. A sharp cliff hiding 20% of the light would have been found in 95 to 99% of them at cutoffs from 0.98 to 1.45 micrometres, one hiding 15% in 79 to 94%, one hiding 10% in a third to a half. The search is blind between 1.04 and 1.15 micrometres, where silicon's own cutoff sits. **Corrected on 20 November ([test 08](test-08-the-scatter-rule-and-deep-cliffs.md)): the shares for cliffs hiding 15% and 20% were too high for the search as it stood; a rule threw such stars out before they were judged.** |

## 1. Question

Does any star in the Kepler field carry a cliff in its spectrum: dimmer by a fixed share bluer than some
wavelength, and untouched beyond it? And did any star change between two SPHEREx visits in the bluer detector
alone?

## 2. What each reading predicts

As in [test 01](test-01-spherex-pilot-45-stars.md), section 2. Added here: a swarm whose cover changed between two
visits, with a cutoff near 1.1 micrometres, moves the star's level in detector 1 and leaves detector 2 alone. A
star that varies by itself moves both, the blue more than the red.

## 3. Data

The Kepler field was taken first because the stars of ideas 1 and 2 are in it, and Boyajian's star.

| | |
|---|---|
| Images read | 4,200 of 4,200 (28 failed when the Mac woke and were read on the next start) |
| Read | 115 GB: the picture and the flags of each image, about 27 of its 62 MB |
| Measurements | 42,182,573, of 310,011 stars |
| Images per star | about 150 before the rules for single images, about 125 after |
| Kept on disk | one table of 1.8 GB (`cutoff/out_patch_kepler/rows.npy`, not in the repository) |

The plan for the night held six more patches (`cutoff/night.txt`, `night2.txt`). None was read.

## 4. Method

**Reading** (`patch.py`). Each image is read once and every listed star on it is measured: the 5 x 5 pixel sum of
test 01. Checked against the reader of test 01 on two stars and six images: the same numbers to the last digit.

**Rules for single images** (`search2.py`). An image of a star is dropped if any pixel of the 5 x 5 box is flagged;
if the star does not look like a star (3 x 3 sum outside 0.80 to 1.06 of the 5 x 5 sum, or far from that star's
usual share); or if the sky around it is raised (more than six spreads above that star's usual background in that
detector). 84% of the images stay.

**Search** (`search3.py`).

1. Per star, the cliff depth and its uncertainty at 75 trial cutoffs from 0.82 to 1.56 micrometres, with the fit
   of test 01. A trial cutoff counts only if the star has 6 or more images within 0.15 micrometres on each side.
2. Clean stars: 70 or more images, 6 to 110 mJy, single-image scatter up to 4%, a Gaia colour, and a 7 x 7 sum not
   unusually larger than the 5 x 5 sum (no neighbour in the box).
3. Stars that changed between visits by 3% or more and 5 times the uncertainty, in either detector, are set aside.
4. The rest are put into 20 groups of equal size by Gaia colour. At every trial cutoff the group's middle depth
   is taken off and the remainder is divided by the star's own uncertainty and the group's own spread combined.
5. Trial cutoffs from 1.04 to 1.15 micrometres are left out.
6. The score at a cutoff is the middle one of its own value and its two neighbours'. The star's score is the
   highest. Positive means the blue side is dimmer.
7. The bar, for each of four zones of cutoffs: the highest score any star reached there, plus half a point.

**Fake cliffs** (`fake_cliffs3.py`). In 3,000 of the judged stars, taken at random, a known share of the light
bluer than a cutoff is removed in every image; the star is fitted again and scored against its group as above.

## 5. Results

### 5.1 What fooled the first two versions of the search

The search built into `patch.py` scores a star by its own fit alone. Its list (230,516 stars, 1,136 above 6, 220
above 8) was led by things that are not cliffs. Each was found by looking at single stars and single images.

| What topped the list | What it was | What was changed |
|---|---|---|
| "Cliffs" of 30 to 50% near 1.0 micrometre in Sun-like stars, scores up to 28 | A band of raised and changing sky at 1.06 to 1.10 micrometres at the red end of detector 1 (background 0.3 to 1.8 MJy/sr against the usual 0.17), with single wild images there: one 13 times the star's brightness, with a 3 x 3 sum of 7% of the 5 x 5 sum. The image headers carry a model of helium glow (keywords `HE_AG_*`): the helium line of Earth's upper atmosphere at 1.083 micrometres | The rules for single images; no trial cutoffs from 1.04 to 1.15 micrometres |
| A bright star with +24% at 1.41 micrometres and +2% at 1.40; another with -30% at 0.95 and +29% at 1.00 | A fit gone wild where the star has few images on one side of the cutoff | 6 images needed on each side; a cliff must hold at three neighbouring cutoffs |
| 340 red stars with cliffs of about 8% beyond 1.35 micrometres, 63 hot blue stars with about 7% near 0.9 | Their own spectra: bands in red stars, hydrogen lines in hot ones | Judging against stars of the same colour |
| Gaia DR3 2075716810381985152, a 28% cliff at 1.01 micrometres that holds at five neighbouring cutoffs (score 9.7) | A red variable star. Detector 1 saw it at 0.61, 0.70 and 0.95 of its median in three visits, detector 2 at 1.15, 1.19 and 1.11. Its colours were photographed at different times, so the change in time shows up as a step in wavelength | Stars that changed between visits are set aside |
| Outliers of both signs among the brightest stars (0.6% of stars of 110 to 140 mJy against 0.1% of fainter ones) | The detector starting to overflow | Upper limit lowered from 140 to 110 mJy |

### 5.2 The search that stands

| | |
|---|---|
| Stars in the list | 310,011 |
| With enough good images to scan | 247,978 |
| Bright and steady enough | 189,825 |
| Clean (not crowded) | 169,295 |
| Set aside because they changed between visits | 333 |
| Judged | 168,962 |
| Uncertainty of a cliff in one star, median | 1.6% |
| Cutoffs at which a typical star can be judged | 59 of 75 |
| Score: median, 99%, 99.9%, highest | 1.7, 3.4, 4.2, 8.1 |
| Stars at or above 4, 5, 6, 7, 8 | 327, 26, 5, 1, 1 |

By zone of cutoffs:

| Zone, micrometres | Highest score | Bar | Stars at or above 5 |
|---|---|---|---|
| 0.82 to 0.92 | 8.1 | 8.6 | 9 |
| 0.92 to 1.04 | 6.2 | 6.7 | 2 |
| 1.15 to 1.35 | 5.8 | 6.3 | 8 |
| 1.35 to 1.57 | 6.3 | 6.8 | 10 |

The bar is the highest score plus half a point, so by construction no star clears it. What the top of the list
looks like (Gaia DR3 numbers; printout `cutoff/search_kepler.txt`, table `cutoff/out_patch_kepler/search3.csv`):

- 2078690027257303808, score 8.1: +11.4 ± 1.3% at 0.84 micrometres, where its colour group shows -1.8%. Colour
  0.54, no Gaia temperature. The step sits at the hydrogen limit near 0.82 micrometres, as in hot stars; a hot
  star reddened by dust into the colour group of cooler stars would look like this. Not checked.
- 2128419009727574656, 6.8: a hot star (12,225 K), +13.6% at 0.87. Hydrogen.
- 2080277241006333568, 6.3: a red star, +13.6% at 1.49 where its group shows +2.0%.
- 2081812326738057216, 6.3: +8.8% at 0.86, colour 0.70, no Gaia temperature. Like the first.
- 2097202195288092416, 6.2: a hot star (9,527 K), +11.6% at 0.92. Hydrogen.
- Then a tail between 5.1 and 6.0 of hot stars near 0.85 to 0.89, cool stars near 1.3 and 1.5, and two faint stars.

The other side, which no swarm gives (blue side brighter): 254 stars at or below -5, 179 at or below -6, 163 at or
below -7. Of the 179, all but 25 sit at 0.92 to 1.04 micrometres, next to the join. So the instrument and the
stars together reach further on the side that cannot be a swarm than on the side that could.

No star has had a second look. Nothing is a candidate.

### 5.3 What the search would have found

3,000 real stars, bars as in 5.2. Share of stars in which a sharp fake cliff is found:

| Light hidden | Cutoff 0.90 | 0.98 | 1.20 | 1.30 | 1.45 micrometres |
|---|---|---|---|---|---|
| 5% | 0 | 0 | 0 | 0 | 0 |
| 8% | 2% | 12% | 15% | 12% | 5% |
| 10% | 9% | 31% | 44% | 44% | 22% |
| 15% | 43% | 79% | 94% | 93% | 83% |
| 20% | 73% | 95% | 99% | 99% | 96% |

For stars of 20 mJy and more (1,436): 10% is found in 13%, 41%, 55%, 55%, 29%; 15% in 46%, 83%, 97%, 95%, 87%.
Printout: `cutoff/fake_cliffs_kepler.txt`.

This is three to four percentage points of light worse than the pilot suggested (10% found in 9 stars of 10).
The pilot's bar of 5.8 rested on 33 stars; a field of 169,000 holds rarer kinds of star and raises it.

**An edge shaped like real silicon** (`extra/fake_silicon3.py`, the same 3,000 stars). The light is taken away the
way a silicon sheet absorbs it ([test 01](test-01-spherex-pilot-45-stars.md), 5.5). The search knows only sharp
cliffs and leaves out 1.04 to 1.15 micrometres, so it can catch only the part of the fade bluer than 1.04. Share
of stars in which the edge is found, by the share of light hidden where the sheet is fully opaque:

| Sheet | 10% | 15% | 20% | 30% | 40% |
|---|---|---|---|---|---|
| 0.2 mm (an ordinary wafer) | 0 | 1% | 10% | 54% | 84% |
| 0.02 mm | 0 | 0 | 0 | 0 | 0 |

Printout: `cutoff/fake_silicon_kepler.txt`.

### 5.4 Changes between visits

156,070 clean stars have two visits or more.

| | Stars |
|---|---|
| Changed by 3% or more and 5 times the uncertainty in either detector | 333 (0.21%) |
| Detector 1 changed by 4% or more | 234 |
| Detector 2 changed by 4% or more | 42 |
| Detector 1 changed, detector 2 held still (at most half as much, allowing for its uncertainty) | 57 |
| The mirror case: detector 2 changed, detector 1 held still | 10 |

The 57 are spread over 29 cells of 3 by 3 degrees (at most 4 in one) and over all pairs of visits. 42 are dimmer
in the later visit and 15 brighter; the 10 mirror cases split 5 and 5.

**Second look at the lean** (`extra/changers.py`, 17 November). The middle level of all clean stars, in stretches
of 20 days, shows detector 1 sliding from +0.4% in May 2025 to -0.2% in May 2026 against the stars' own smooth
curves, while detector 2 stays between +0.1 and +0.5%. That is a drift of the instrument or of its calibration,
about 0.6% in a year. With the middle level of each stretch taken off:

| | Stars | Dimmer later | Brighter later |
|---|---|---|---|
| Detector 1 changed by 4% or more | 208 | | |
| Detector 2 changed by 4% or more | 45 | | |
| Detector 1 changed, detector 2 held still | 51 | 30 | 21 |
| The mirror case | 11 | 5 | 6 |

The lean is gone. What stays is that changes in the bluer detector alone are five times as common as the
opposite. Ordinary stars vary more in the blue, so that by itself is what nature gives. The 51 are mostly faint
stars with a single-image scatter of 2.4 to 3.9%, and their changes are 5 to 9%. None has been looked at one by
one. List as measured: `cutoff/out_patch_kepler/search3_changes.csv`.

## 6. What it rules out, and what it cannot

- For the 168,962 clean stars of this field, between red magnitude 10.5 and 14.2: no sharp cliff hiding 20% of
  the star's light at a cutoff between about 0.95 and 1.5 micrometres (found in 95 to 99% of the test stars), and
  probably none hiding 15% (79 to 94%). Near 0.9 micrometres the hydrogen features of hot stars raise the bar:
  73% at 20%.
- **Blind from 1.04 to 1.15 micrometres.** Silicon's cutoff (1.11) is in that gap.
- **Weak for real silicon.** A swarm of panels like ordinary silicon wafers would have to hide 30 to 40% of its
  star's light to be found in most stars (5.3). Thin silicon, which fades out gradually, would not be found at all.
- Not tested: cutoffs redder than 1.56 micrometres; stars brighter than 110 mJy, fainter than 6 mJy, crowded (20,530 dropped for a
  neighbour in the box) or variable.
- A swarm hiding less than about 10% of its star's light is out of reach of this method as it stands.

## 7. Open points

- The 51 stars that changed in detector 1 alone (5.4). An independent record of their brightness between May 2025
  and October 2026 would tell a real change from a fault of the measurement; we have not looked for one.
- Whether the two top stars without a Gaia temperature are reddened hot stars. Their Gaia spectra would tell.
- The gap at 1.04 to 1.15 micrometres. Every image holds thousands of ordinary stars, so the join could be
  calibrated image by image, and the helium glow sits in known rows of the detector.
- The colour groups are coarse at the red end, where giants, dwarfs and reddened stars share a colour.
- The first interim script had no entry guard and restarted itself in its helper processes for ten minutes on
  16 November. It did not touch the reading.

## 8. How to reproduce

    cd cutoff
    ../flarestack/.venv/bin/python patch.py lists --name kepler --ra 290.667 --dec 44.5 --radius 8.5
    caffeinate -is ../flarestack/.venv/bin/python patch.py run --name kepler --workers 24      # 115 GB read; restartable
    ../flarestack/.venv/bin/python patch.py finish --name kepler
    ../flarestack/.venv/bin/python extra/search3.py kepler scan       # 7 minutes
    ../flarestack/.venv/bin/python extra/search3.py kepler judge
    ../flarestack/.venv/bin/python extra/fake_cliffs3.py kepler
    ../flarestack/.venv/bin/python extra/look.py kepler 2078690027257303808                    # one star, numbers and picture

The Mac must stay awake: on power, lid open. `patch.py search` and `extra/search2.py`, `extra/sieve.py` and
`extra/outliers.py` are the earlier versions of the search, kept as the record of 5.1.

## 9. Corrections and changes

- **20 Nov, [test 08](test-08-the-scatter-rule-and-deep-cliffs.md).** The shares given in this note for cliffs hiding 15% and 20% of the light were too
  high. A faked star was never put through the rule "scatter up to 4%", which is measured around a curve
  without a cliff, and a star with a deep cliff fails it. The numbers were not worked out again for the
  search of this test. For the search as it stood in test 07: 15% hidden was found in 63 to 88% of the stars
  of the six patches from 0.90 to 1.30 micrometres (printed there: 92 to 98%) and 20% in 28 to 47% (printed:
  96 to 100%); in the Kepler field 47 to 70% and 21 to 50%. For 10% and less nothing changes. With rule 9 of
  test 08 the printed numbers hold again to within a few points. The shares for an edge shaped like a silicon wafer
  (54% at 30% hidden, 84% at 40%) were too high for the same reason: test 08, 5.7.
- 16 November, evening report: "about 900 GB to read if all seven patches finish". One patch was read.
- 16 November, 21:17, first look: "the highest score is 8.3 and every score of 6 or more sits in a known natural
  family or is marginal". That was the second version, on 14,220 stars. The third version replaces it.
- 17 November, 07:35, morning summary: 427 stars at 6 or more, 45 outside the known families. Second version, on
  half the field. Replaced by 5.2.

## 10. Sources

- [IRSA, SPHEREx](https://irsa.ipac.caltech.edu/Missions/spherex.html): the images.
- [Gaia archive](https://gea.esac.esa.int/archive/): the star list (Gaia DR3).
