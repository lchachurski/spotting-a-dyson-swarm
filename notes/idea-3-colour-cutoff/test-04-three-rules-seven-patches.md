# Test 04: three more rules, and all seven patches judged again

| | |
|---|---|
| Idea | 3, colour cutoff |
| Status | done. No star above the bar. Second look at star F and at the star that holds the highest bar |
| Dates | 18 November 2026: reading of `cap4` (08:52 to 10:47) and `cap5` (15:43 to 17:18), machine only; rules, judging and second look 20:04 to 20:44 |
| Data | SPHEREx spectral images of detectors 1 and 2 for two more circles on the sky (section 3): 12,283 images read. The tables of the five patches of [test 02](test-02-kepler-field.md) and [test 03](test-03-four-patches-away-from-the-milky-way.md). Gaia DR3: what its module for hot stars says of 1,187 hot stars and of six stars at the top of the Kepler field's list |
| Cost | expected for the two patches: 310 GB to read. Real: 346 GB in 3.3 hours of reading, none failed; tables 0.8 GB kept, not in git. Judging all seven patches again with fake cliffs: 4.5 to 5.5 minutes of machine time per run, run twice. AI work: about 40 minutes. No money |
| Tool | new: `cutoff/extra/search4.py`, `cutoff/extra/fake_cliffs4.py`, `cutoff/run_search4.sh`, `cutoff/extra/shared_runs.py`, `cutoff/when_gaia_is_back.sh`. Unchanged: `patch.py`, `step.py`, `extra/search2.py`, `extra/search3.py` (its scan is reused) |
| Result in one line | 438,183 clean stars judged in seven patches. In the six patches away from the Milky Way no star scores above the bars of the Kepler field, and their highest scores are now 4.1 to 6.1, where the earlier search had 4.2 to 11.3. Star F is an ordinary hot star of low gravity. The star that holds the highest bar is a hot star reddened by dust, by Gaia's own classification. A sharp cliff hiding 20% of the light would have been found in 90 to 100% of the stars of the six patches. **Corrected on 20 November ([test 08](test-08-the-scatter-rule-and-deep-cliffs.md)): the shares for cliffs hiding 15% and 20% were too high for the search as it stood; a rule threw such stars out before they were judged.** |

## 1. Question

Test 03 found three things the search had no rule for. Do rules against them take the false alarms away
without taking real cliffs away? And with the rules in place, does any star in seven patches of sky, two of them
new, stand out?

## 2. What each reading predicts

As in [test 03](test-03-four-patches-away-from-the-milky-way.md), section 2. Added here:

- A swarm that is always there dims the same wavelengths on every day. A brief event dims them on its day
  only. So a star whose low exposures are low **against its own images of other days at the same wavelength**
  changed in time; a cliff does not pass that test (*Worked out*, and checked with fake cliffs, 5.7).
- Hot stars have a step of their own near 0.86 micrometres. A cliff in a hot star at that wavelength would add
  to it. Both readings predict a step there. Only a step larger than hot stars of the same temperature and
  gravity show would speak for a cliff. Below that: not settled.

## 3. Data

Two more circles away from the Milky Way, read on 18 November by `run_patch.sh`, machine only:

| | cap4 | cap5 |
|---|---|---|
| Centre (RA, Dec), degrees | 220, +22 | 170, -2 |
| Radius, degrees | 12 | 12 |
| Area, square degrees | 451 | 451 |
| Stars in the list | 74,121 | 79,861 |
| Images read | 6,691 | 5,592 |
| Read | 188.8 GB in 1.8 hours | 157.3 GB in 1.5 hours |
| Measurements | 9,509,465 | 8,634,415 |
| Images that failed | 0 | 0 |

`cap5` waited for the Gaia archive: its star list was aborted on 17 November and again on 18 November at about
10:48, and at 14:57 the archive showed a downtime page. `when_gaia_is_back.sh` asked every 15 minutes; the
archive answered at 15:43.

All seven patches together: 38,667 images, 89.1 million measurements of 702,830 listed stars, 2,682 square
degrees, 6.5% of the sky. No star is judged in two patches (checked: 438,183 different Gaia numbers).

From the Gaia archive, for the second looks (*Known*, Gaia DR3): for every scanned star with BP-RP below 0.25,
6 to 90 mJy and 70 images or more (1,187 stars), the temperature, gravity, class and reddening that Gaia's
module for hot stars gives (table `astrophysical_parameters`, fields `teff_esphs`, `logg_esphs`,
`spectraltype_esphs`, `ebpminrp_esphs`), with parallax and variability flag. The same for six stars at the top
of the Kepler field's list.

## 4. Method

**The three rules** (`extra/search4.py`). They were written down before any new score was looked at.

1. *Brief changes.* A star is set aside and listed if a run of its exposures is low, or high, while the same
   star is normal at the same wavelengths on other days.
   - An exposure is low if the star is fainter in it than its own smooth curve by the threshold or more. The
     threshold is 6%, or 4 times the star's scatter around that curve if that is more (8% at the median).
   - A run is a row of kept exposures in order of time, each low, no more than 0.1 days from one to the next:
     3 exposures or more, or 2 that are low by twice the threshold.
   - The run counts only if at least 2 of its exposures are lower, by the threshold or more, than the middle of
     the star's own kept images within 0.025 micrometres of them, in the same detector, taken more than half a
     day earlier or later.
   - Runs of high exposures are treated the same way, mirrored. On the bluer side of the join a run of high
     exposures fools the fit just as a run of low ones does on the redder side.
2. *Hot stars.* Stars with a Gaia colour BP-RP below 0.25 form a colour group of their own, pooled over all
   seven patches, because one patch holds too few of them (68 to 99; the Kepler field 498). The other stars are
   put into 20 groups by colour within their patch, as before.
3. *Brightness.* The limit drops from 110 to 90 mJy.

Everything else is as in `search3.py`: its scan (cliff depth and uncertainty at 75 trial cutoffs) is reused
unchanged.

**The bars.** As before, the bar of a zone of cutoffs is the highest score a real star reaches there plus half
a point, at least 5. The Kepler field is judged first and sets the bars; a star of another patch above them
gets a second look before anything is said about it.

**Fake cliffs** (`extra/fake_cliffs4.py`). As in test 02: 3,000 judged stars per patch, a known share of the
light bluer than a cutoff removed in every image, the star fitted and scored again. New: the faked star goes
through rule 1 first, and if the rule sets it aside the cliff counts as not found. The bar to clear is the
higher of the patch's own and the Kepler field's. A second table uses the patch's own bars alone, as tests 02
and 03 did. A separate run takes every judged hot star of all patches (973).

**Second looks.** Star F (Gaia DR3 1452817080654395392), the one star of `cap4` above the Kepler bars under the
earlier search, and the stars that hold the bars now: where each sits among the 1,097 hot stars with a measured
step, against Gaia's temperature and gravity.

**Runs that several stars share** (`extra/shared_runs.py`). If several stars show a run of low exposures in the
same half hour, the exposures could be at fault and not the stars. For the largest such groups, the other stars
on the same exposures are compared with their own brightness on other days, in the same band of the detector
and elsewhere on the image.

## 5. Results

### 5.1 How many stars

| | Kepler | north | mid | cap2 | cap3 | cap4 | cap5 | All |
|---|---|---|---|---|---|---|---|---|
| Scanned | 247,978 | 61,874 | 50,372 | 56,588 | 59,247 | 71,115 | 76,373 | 623,547 |
| Bright and steady enough, 6 to 90 mJy | 184,210 | 53,847 | 44,587 | 51,111 | 50,516 | 63,705 | 62,233 | 510,209 |
| Clean (not crowded) | 164,582 | 45,413 | 37,608 | 43,181 | 42,738 | 53,339 | 52,216 | 439,077 |
| Set aside: changed between visits | 333 | 30 | 33 | 31 | 20 | 37 | 40 | 524 |
| Set aside: brief change (and not the above) | 150 | 38 | 25 | 33 | 38 | 41 | 45 | 370 |
| **Judged** | 164,099 | 45,345 | 37,550 | 43,117 | 42,680 | 53,261 | 52,131 | **438,183** |
| of them hot | 498 | 81 | 68 | 74 | 76 | 99 | 77 | 973 |

The earlier search judged 449,185 stars in the same seven patches (the two new ones: 54,490 and 53,187). Most
of the difference is the lower brightness limit.

### 5.2 The scores

Median score 1.7 in every patch; 99% of stars below 3.3 to 3.4; 99.9% below 4.1 to 4.3.

Highest score in each zone of cutoffs, earlier search and this one:

| Patch | 0.82 to 0.92 um | 0.92 to 1.04 | 1.15 to 1.35 | 1.35 to 1.57 |
|---|---|---|---|---|
| Kepler | 8.1, now 8.6 | 6.2, now 5.1 | 5.8, now 5.9 | 6.3, now 6.5 |
| north | 8.7, now 4.8 | 4.4, now 4.4 | 6.1, now 6.1 | 5.5, now 5.4 |
| mid | 7.3, now 5.4 | 4.8, now 4.1 | 10.7, now 5.4 | 7.2, now 5.4 |
| cap2 | 8.4, now 5.9 | 4.2, now 4.2 | 5.6, now 5.3 | 5.8, now 5.3 |
| cap3 | 7.3, now 4.7 | 4.6, now 4.6 | 8.2, now 5.0 | 8.2, now 5.4 |
| cap4 | 11.3, now 6.1 | 5.0, now 4.9 | 5.1, now 5.1 | 5.9, now 5.2 |
| cap5 | 7.9, now 5.1 | 4.7, now 4.7 | 4.9, now 5.0 | 5.5, now 5.5 |

Bars set by the Kepler field: 9.1, 5.6, 6.4 and 7.0 (earlier 8.6, 6.7, 6.3, 6.8).

**No star of the six other patches is above them.** Their highest scores now lie between 4.1 and 6.1 and are
alike from patch to patch, which is what the far end of a spread of 40,000 to 50,000 ordinary stars looks like.

What became of the stars that topped the earlier lists:

- A, B and C of test 03 (scores 10.7, 8.2, 8.2): set aside by rule 1, with 3, 1 and 1 runs of low exposures.
- D of test 03 (7.2, 107 mJy): out by rule 3.
- E of test 03 (8.7) and F (11.3 in `cap4`): judged among hot stars now. E is no longer among the 2,000 highest
  of its patch; F scores 3.9.
- Gaia DR3 3857790756853355008 in `cap5` (6.8 in the earlier search, an apparent cliff of 21% at 0.83
  micrometres): set aside by rule 1. Four exposures within minutes at 0.77 to 0.83 micrometres are 20% low,
  and on those exposures some 400 other stars are within 1% of their usual brightness.

Printout: `cutoff/search4.txt`; the 2,000 highest of each patch: `cutoff/out_patch_<patch>/search4.csv`.

### 5.3 The stars that hold the bars

By construction the highest stars of the Kepler field are not above their own bars. One of them stands out
from all six other patches by 2.5 points, so it got a second look; the others are listed with what Gaia says
(*Known*, Gaia DR3).

| Zone | Gaia DR3 | Score | What the search sees | What Gaia says |
|---|---|---|---|---|
| 0.82 to 0.92 | 2078690027257303808 | 8.6 | +11.4 ± 1.3% at 0.84 um; colour 0.54, judged with stars like the Sun | hot-star module: 9,924 K, class B, log g 3.2, reddening E(BP-RP) 0.59; 8.6 degrees from the plane of the Milky Way |
| 0.92 to 1.04 | 2097202195288092416 | 5.1 | +11.6 ± 1.4% at 0.92 um; a hot star (colour 0.05), judged with hot stars | 9,437 K, class A, log g 4.1 |
| 1.15 to 1.35 | 2086448353089047808 | 5.9 | +10.8 ± 1.8% at 1.26 um; 87 mJy | variable, classified as an eclipsing pair (score 0.96); hot-star module 14,491 K, reddening 0.64 |
| 1.35 to 1.57 | 2080277241006333568 | 6.5 | +13.6 ± 1.1% at 1.49 um; a red star (colour 1.61) whose group shows +2.0% | class K |

**The first one is a hot star behind dust** (*Known* for the temperature and the reddening, from Gaia). Its
colour without the dust would be about -0.05, so it belongs with the hot stars; the dust moved it among stars
like the Sun, and the search judges by colour. Judged against the hot stars its score would be 4.0, below every
bar (*Worked out*). Its step, 11.3 ± 1.1% in the middle of the cutoffs 0.84 to 0.87, is large even for a hot
star: the relation of 5.5 expects 5.8% for its temperature and gravity, and it is 2.9 spreads above that. Six
stars of the hot group have a step of 9.5% or more, the largest 14.0%. So: a hot star at the high end of its family.
A hot star with a small cliff on top would look the same to this search; that part is not settled (section 2).

The third in the list of the Kepler field (Gaia DR3 2081812326738057216, score 6.3 at 0.86) is of the same
kind: 10,624 K, class B, reddening 0.77; judged as a hot star it would score 2.3.

The third bar is held by a star Gaia already lists as an eclipsing pair. Rule 1 did not catch it, because none
of its eclipses fell on a run of our exposures. The search does not use Gaia's variability flag (section 7).

### 5.4 Star F

Gaia DR3 1452817080654395392, `cap4`, 35 mJy, colour -0.01. Under the earlier search: score 11.3, an apparent
cliff of 10.8 ± 1.0% at 0.84 micrometres, the highest score of any patch. It was not looked at until now.

- It is a hot star by Gaia (*Known*): 9,713 K, class A, log g 2.5, not flagged variable. Its parallax is
  0.096 ± 0.030 thousandths of an arcsecond: many thousands of light years away and yet of magnitude 11.8, so it
  gives out far more light than an ordinary star of that temperature (*Worked out*). That is what low gravity
  means: a large, puffed-up star.
- Among the 1,097 hot stars with a measured step, the step grows as gravity falls (*Worked out*, 5.5): the
  relation expects 8.3% for F's temperature and gravity. F shows 10.0 ± 1.0% (the middle of the cutoffs 0.84 to
  0.87), 0.9 spreads above. F has the lowest gravity of all 1,024 hot stars with a Gaia gravity.
- Judged among hot stars its score is 3.9, rank 149 in its patch.
- It has no run of low or high exposures and did not change between visits.

So F is an ordinary hot star of low gravity. A caution: 2.5 is the lowest value in our list and may be the
lowest that Gaia's module gives; we did not check. The parallax says the same thing independently.

### 5.5 Hot stars: the step depends on gravity

1,097 hot stars of the seven patches have a step measured at 3 or 4 of the cutoffs 0.84 to 0.87 micrometres
(middle value +3.1%, 5% of them below -0.3%, 5% above +7.2%). Gaia's module for hot stars gives temperature and
gravity for 1,024 of them (*Known*). Against those (*Worked out*):

| Gravity, log g | Stars | Step: lowest tenth, middle, highest tenth |
|---|---|---|
| below 3.0 | 13 | +1.6, +6.6, +8.7% |
| 3.0 to 3.2 | 39 | +3.2, +4.9, +7.0% |
| 3.2 to 3.4 | 222 | +2.8, +5.1, +7.5% |
| 3.4 to 3.6 | 91 | +2.7, +4.8, +6.9% |
| 3.6 to 3.8 | 82 | +1.8, +3.7, +6.4% |
| 3.8 to 4.0 | 180 | +0.7, +2.4, +4.7% |
| 4.0 to 4.2 | 261 | +0.1, +2.0, +4.5% |
| 4.2 to 4.4 | 133 | -0.1, +1.6, +3.5% |

- The order of the stars by step follows their order by gravity (rank correlation -0.62); it does not follow
  temperature (+0.07), though the hottest (above 13,000 K) and coolest (below 8,500 K) have smaller steps.
- A straight fit, step = 3.5% - 3.63% per unit of log g above 3.8, with a small term for temperature, leaves a
  spread of 1.5% where there was 2.3%.
- E of test 03: 9,199 K, log g 3.3; the relation expects 5.3%, E shows 5.8 ± 1.1% in the middle of the four
  cutoffs (7.9% at 0.86 alone). E is explained by more than family resemblance now.

The cause is our *Guess*, as before: hydrogen in the star's own atmosphere, whose lines crowd together bluer
than 0.87 micrometres. That such features grow in stars of low gravity is standard for stars of this
temperature; we did not look up a source for it.

### 5.6 What the rule against brief changes set aside

371 clean stars: 366 with a run of low exposures, 5 with a run of high ones (one of the 371 also changed
between visits). That is 0.07 to 0.09% of the clean stars of each patch. List per patch:
`cutoff/out_patch_<patch>/search4_brief.csv`.

- The typical run: 2 to 4 exposures within minutes, 10 to 33% low. That is what an eclipse of a pair of stars
  looks like (test 03); for three of them TESS showed it. For the others it is a *Guess*.
- 77 of the 366 runs share their time, within half an hour, with another star's run. We looked at the seven
  largest groups (`cap5` and the Kepler field): on the same exposures the other stars, 400 to 17,000 per
  exposure, are within about 1% of their usual brightness, in the same band of the detector and elsewhere. So the exposures
  are not at fault.
- 22 of the 77 are close doubles: two Gaia stars within 10 arcseconds that our box of 30 arcseconds measures
  as one, so one event is listed twice. For the rest, chance is enough (*Worked out*, roughly): the exposures
  of a patch add up to about 7 to 10 days, so with 40 to 150 runs in a patch several fall in the same half hour.
- One group of four in `cap5` (MJD 61017.006), 1 to 4 degrees apart at four different wavelengths, is larger
  than we would expect by chance. Not understood, and not pursued.

### 5.7 What the search would have found

Share of 3,000 real stars per patch in which a sharp fake cliff is found. Bar: the higher of the patch's own
and the Kepler field's. The six patches away from the Milky Way are given as a range.

| Hidden | Patches | 0.90 um | 0.98 um | 1.20 um | 1.30 um | 1.45 um |
|---|---|---|---|---|---|---|
| 20% | Kepler | 68% | 98% | 100% | 99% | 97% |
| 20% | six others | 90 to 96% | 99 to 100% | 99 to 100% | 98 to 100% | 94 to 99% |
| 15% | Kepler | 37% | 89% | 94% | 93% | 81% |
| 15% | six others | 56 to 73% | 96 to 98% | 92 to 97% | 89 to 97% | 69 to 88% |
| 10% | Kepler | 7% | 50% | 43% | 43% | 20% |
| 10% | six others | 8 to 17% | 62 to 76% | 35 to 58% | 21 to 45% | 6 to 19% |
| 8% | Kepler | 1% | 25% | 13% | 12% | 4% |
| 8% | six others | 1 to 3% | 33 to 46% | 9 to 20% | 3 to 11% | 1 to 2% |

With each patch's own bars alone, as in tests 02 and 03, the six others reach: 15% hidden, 94 to 97%, 97 to
99%, 93 to 99%, 89 to 98%, 87 to 97%; 10% hidden, 53 to 69%, 71 to 84%, 35 to 71%, 21 to 61%, 27 to 49%. The
difference is the bar near 0.9 micrometres: 9.1 from the Kepler field's reddened hot star, against 5.2 to 6.6
of their own.

Against test 03: `mid` and `cap3`, which the eclipsing pairs had weakened, are back in line (15% hidden at
1.30 micrometres: 5% and 51% then, 92% and 91% now).

**Rule 1 costs almost nothing.** It set aside at most 0.9% of the fake cliffs (20% hidden at 1.45 micrometres);
at 0.98 micrometres none.

**Hot stars** (all 973, judged against each other):

| Hidden | 0.86 um | 0.90 um | 0.98 um | 1.20 um | 1.45 um |
|---|---|---|---|---|---|
| 20% | 18% | 94% | 100% | 100% | 78% |
| 15% | 0% | 49% | 93% | 90% | 39% |
| 10% | 0% | 1% | 25% | 38% | 4% |

With each patch's own bars: 20% at 0.86 is found in 52%, 15% in 35%. So for hot stars a cliff at 0.86
micrometres stays hidden behind the stars' own step unless it takes a fifth of the light or more.

Printouts: `cutoff/fake_cliffs4_<patch>.txt`, `cutoff/fake_cliffs4_hot.txt`.

### 5.8 Changes between visits

Not worked on. Stars whose bluer detector changed by 4% or more while the redder held still, and the mirror
case, as this search counts them (before the instrument's drift is taken off): Kepler 56 and 10, north 2 and 0,
mid 3 and 0, cap2 3 and 1, cap3 0 and 0, cap4 4 and 0, cap5 4 and 0. Lists:
`cutoff/out_patch_<patch>/search4_changes.csv`. None has been looked at one by one.

## 6. What it rules out, and what it cannot

- For the 274,084 judged stars of the six patches away from the Milky Way: no sharp cliff hiding 20% of the
  star's light at the five cutoffs tried, 0.90 to 1.45 micrometres (found in 90 to 100% of the test stars), and
  probably none hiding 15% from 0.98 to 1.30 micrometres (89 to 98%).
- For the 164,099 of the Kepler field: the same at 20% from 0.98 micrometres on (97 to 100%); at 0.90
  micrometres 68%.
- Near 0.98 micrometres a cliff hiding 10% would have been found in 62 to 76% of the stars of the six patches
  and in half of those of the Kepler field. Below 10% the search finds little anywhere.
- **Still blind from 1.04 to 1.15 micrometres**, where silicon's cutoff sits, and still weak for an edge shaped
  like real silicon (test 02, 5.3). Neither was worked on here.
- **Hot stars near 0.86 micrometres: not settled below 20%.** Their own step, which depends on gravity, covers
  a cliff there (5.7). Both readings predict a step.
- Not tested: stars brighter than 90 mJy or fainter than 6 mJy; crowded stars; the 894 stars set aside for
  changing, between visits or briefly; cutoffs redder than 1.56 micrometres.
- Only one star of the present lists was looked at one by one (5.3), and F. The statement "no star above the
  bar" rests on the bar, and the bar rests on the Kepler field's highest stars being ordinary. For the one
  that stands out, that was checked.

## 7. Open points

- **Hot stars behind dust.** The search knows hot stars by colour. Gaia's own class for hot stars would move
  the reddened ones into the hot group. For the Kepler field that would lower the bar near 0.9 micrometres
  from 9.1 to 6.8 or less, and with it the bar for every patch.
- **Gaia's variability flag is not used.** A star that Gaia lists as an eclipsing pair holds one of the bars.
  Setting aside the stars Gaia flags as variable is one more general rule; how many stars it costs is not
  counted yet.
- **Gravity.** Judging a hot star against hot stars of its own gravity would shrink the family's spread from
  2.3 to 1.5% near 0.86 micrometres. It needs Gaia's gravities for every hot star, which we now have.
- The stars that changed in one detector alone (5.8): not looked at.
- Close doubles are judged twice, once per Gaia entry. Not counted over all stars; 11 pairs among the 366.
- The list of brief dimmings is a by-product: mostly eclipsing pairs, we think, and the place where a passing
  clump of anything would show. One group of four is not understood (5.6).
- Seven images of `cap2` are still unread.

## 8. How to reproduce

    cd cutoff
    sh run_patch.sh cap4 220.0 22.0 12.0          # lists, reading (189 GB), table, search3, fake cliffs
    sh when_gaia_is_back.sh cap5 170.0 -2.0 12.0  # the same, after waiting for the Gaia archive
    sh run_search4.sh                             # events, judge and fake cliffs for all seven patches, 5 minutes
    PY=../flarestack/.venv/bin/python
    $PY extra/shared_runs.py cap5 3               # runs of low exposures that several stars share
    $PY extra/shared_runs.py kepler 4

The Gaia look-ups are plain queries to `https://gea.esac.esa.int/tap-server/tap/sync` on
`gaiadr3.gaia_source` joined with `gaiadr3.astrophysical_parameters`, by `source_id`. The relation of 5.5 was
worked out in a throwaway script from `out_patch_<patch>/search3.npz` (the step is the middle one of the cliff
depths at the cutoffs 0.84, 0.85, 0.86 and 0.87) and that table; it is not in the repository.

Printouts: `cutoff/search4.txt` (all patches), `cutoff/search4_events.txt`, `cutoff/fake_cliffs4_<patch>.txt`,
`cutoff/fake_cliffs4_hot.txt`. The printouts of the second form of rule 1 are kept in
`cutoff/search4_second_form/`. For the two new patches the earlier search's printouts are
`cutoff/search_cap4.txt` and `cutoff/search_cap5.txt`.

## 9. Corrections and changes

- **20 Nov, [test 08](test-08-the-scatter-rule-and-deep-cliffs.md).** The shares given in this note for cliffs hiding 15% and 20% of the light were too
  high. A faked star was never put through the rule "scatter up to 4%", which is measured around a curve
  without a cliff, and a star with a deep cliff fails it. The numbers were not worked out again for the
  search of this test. For the search as it stood in test 07: 15% hidden was found in 63 to 88% of the stars
  of the six patches from 0.90 to 1.30 micrometres (printed there: 92 to 98%) and 20% in 28 to 47% (printed:
  96 to 100%); in the Kepler field 47 to 70% and 21 to 50%. For 10% and less nothing changes. With rule 9 of
  test 08 the printed numbers hold again to within a few points.
- **Rule 1 took three forms on 18 November.**
  1. The first called an exposure low against the star's images of other days and asked for two such images per
     exposure. Tried on the three known eclipsing pairs before any score was seen, it missed star B, whose two
     eclipses fell on the same wavelengths and served as each other's comparison.
  2. The second called an exposure low against the star's smooth curve and compared the whole run with the
     pooled images of other days. All patches were judged with it and the scores were read. Its fake cliffs
     then showed a fault: it set aside 8 to 14% of the cliffs hiding 20% at 1.45 micrometres (5% in the Kepler
     field), because the smooth curve bends at the red end and the pooled images were not like for like.
  3. The third, the one described in section 4, compares each exposure of the run with images at its own
     wavelength. It was written after the scores of the second form had been seen. The scores did not move:
     the same highest score in every zone of every patch, 438,183 stars judged against 438,185, 370 set aside
     against 368.
- Morning report, 09:15: "both should finish around 13:00". `cap4` finished at 10:47; `cap5` could not start
  until the Gaia archive came back and finished at 17:18.
- Page version 30 said of hot stars "a cliff here smaller than about 10% cannot be told from the star itself".
  Measured now: at 0.86 micrometres not below 20% (5.7).
- Test 03 called E "an ordinary hot star" on family resemblance. With Gaia's gravity it is also where the
  relation puts it (5.5).
- The first run of the hot-star script was stopped after five minutes: it re-read a packed table for every
  star. No number came from it.
- `shared_runs.py` first matched the wavelengths of a run too tightly and showed no exposures for two stars of
  one group; corrected before the numbers of 5.6 were taken.

## 10. Sources

- [IRSA, SPHEREx](https://irsa.ipac.caltech.edu/Missions/spherex.html): the images.
- [Gaia archive](https://gea.esac.esa.int/archive/): the star lists, and the tables `gaia_source`,
  `astrophysical_parameters` and `vari_classifier_result` of Gaia DR3.
