# Test 06: the 83 stars that changed in one detector alone

| | |
|---|---|
| Idea | 3, colour cutoff |
| Status | done. As a group the stars are explained, by two ordinary causes. Two stars are not settled one by one |
| Dates | 20 November 2026 (00:00 to 01:11) |
| Data | The measurements of test 04 for the 83 stars, and for each star every SPHEREx image of detectors 4 and 5 (2.42 to 4.42 micrometres): 5.1 GB read, nothing kept but 83 small tables. Gaia's summary of variable stars |
| Cost | expected: a few GB and 10 minutes. Real: 5.1 GB in 48 minutes (one star after another, 25 to 46 s each); no money. The Mac was on battery |
| Tool | `cutoff/extra/changers2.py` (one star at a time), `cutoff/spectra.py batch --det 4,5`, `extra/changers3.py` (the partner detector), `extra/changers4.py` (the sky estimate), `extra/changers5.py` (the star's core), `extra/look6.py` (one star, visit by visit) |
| Result in one line | By the rules set beforehand no star's change is confined to the short wavelengths. The longer wavelengths, photographed in the same exposures, changed too (0.44 of the short-wavelength change in the middle). Two ordinary causes: stars that vary (nearly all of the 16 away from the Milky Way), and crowded stars in the Kepler field whose neighbours' light moves in and out of the measuring box from one visit to the next. |

## 1. Question

Tests 02 and 04 left a list: 72 stars that changed by 4% or more between two visits in detector 1 (0.75 to 1.11
micrometres) while detector 2 (1.10 to 1.65) held still, and 11 the other way round. A swarm with a cutoff near
the join of the two detectors that grew or shrank between two visits would do exactly this. So would ordinary
things. Which is it?

## 2. What each reading predicts

| Reading | Across detector 1 | Detector 2 | 2.4 to 3.8 micrometres, same exposures | The star's core (a box of 3 pixels) |
|---|---|---|---|---|
| A swarm with a cutoff between 1.1 and 2.4 micrometres whose cover changed | the same change at every wavelength | none, at any time | none | changes like the whole box |
| A fault of detector 1 for that star in that visit | anything | none | none | anything |
| A spotted or pulsating star caught in two states | a little more in the blue | the same, if photographed on the same days | about half as much (*Worked out*: a spot 1000 K cooler than a surface of 4,000 to 5,000 K) | changes like the whole box |
| An eclipse, or dust that blocks all colours | the same | the same, if on the same days | the same | changes like the whole box |
| A neighbour's light moving into or out of the measuring box | the same | the same, if the detector lay the same way | by the neighbour's share at that wavelength | holds still |

## 3. Data

The 83 stars are those of `out_patch_<name>/search4_changes.csv` (56 and 10 in the Kepler field, 16 and 1 in
the six other patches). For each, `spectra.py batch` read the star from every image of detectors 4 and 5.

SPHEREx photographs a star through two detectors at once. In three stars checked, every image of detector 4 was
taken within one second of an image of detector 1, with the star at the same place on the detector within 4
pixels; likewise detectors 5 and 2 (*Worked out* from the image tables).

Every image gives three sums around the star: boxes of 3, 5 and 7 pixels (19, 31 and 43 arc seconds). The
search uses the 5-pixel box.

## 4. Method

`changers2.py`, for each star: the change between the two visits in ten bands of wavelength; the change like
for like (each image of the later visit against the earlier visit's images within 0.03 micrometres); its slope
across the detector; the days on which each detector photographed the star; the two halves of each visit; the
same two visits in the clean stars within 0.75 degrees; and what Gaia lists.

Two rules were fixed before their numbers were looked at.

`changers3.py`, the partner detector (4 for detector 1, 5 for detector 2). With c1 the change in the detector
that changed, c4 the change in its partner and s4 its uncertainty: "the light changed there too" if c4 has the
sign of c1, is at least 3 s4 and at least a quarter of c1 (the printout calls this "the star changed", which
5.5 shows to be too quick); "confined to the short wavelengths" if |c4| + 2 s4 is at most a quarter of |c1|;
"cannot tell" otherwise.

`changers5.py`, the star's core. With c5 the change in the 5-pixel box, c3 the change in the 3-pixel box and s3
its uncertainty: "the core changed" if c3 has the sign of c5, is at least 3 s3 and at least 0.6 of c5; "the
core held still" if |c3| + 2 s3 is at most 0.4 of |c5|; "cannot tell" otherwise.

## 5. Results

### 5.1 Why "one detector alone" happens

Within a visit the two detectors photograph a star on different days: 9.0 days apart in the middle, 3 to 18 days
for most (*Worked out*). A star that varies within days to weeks is seen in two states. And the detector lies
differently on the sky from one date to the next, so a neighbour near the edge of the measuring box is inside
it on some days and outside on others.

### 5.2 One star at a time

Of the 72 that changed in detector 1:

- 22 are listed as variable by Gaia (31%; of all judged stars 5.5% are): 14 spotted pairs of the RS Canum
  Venaticorum kind, 4 spotted single stars, 3 long-period variables, 1 pulsating star. For 20 of them Gaia's
  own range is at least half the change we saw.
- The exposures are not at fault: about a thousand clean neighbours of each star, in the same two visits, moved
  by −0.2% in the middle, which is the slow drift found in test 02.
- The change is level across the detector in 63 of 70 stars that could be tested; in 7 it has a slope.

### 5.3 The partner detector

| | Detector 1 changed (72) | Detector 2 changed (11) |
|---|---|---|
| Partner images in both visits | 65 | 11 |
| The light changed there too | 23 (8 of them listed by Gaia) | 2 |
| Confined to the short wavelengths | 0 | 0 |
| Cannot tell | 42 (14 listed by Gaia) | 9 |
| No partner images in one of the visits | 7 | 0 |

For the 65: the partner's change has the same sign in 60. The ratio c4 / c1 is 0.44 in the middle (0.42 to 0.54
for the middle's own uncertainty; 0.13 to 0.86 for two stars in three); weighted over all stars 0.52 ± 0.02. The
22 stars that Gaia lists as variable give 0.49, the 43 it does not list give 0.43. The partner's change is
measured to 1.1% in the middle, which is why most single stars cannot be told.

So the changes are not confined to the short wavelengths. This test does not say what the cause is: a star
whose temperature changed and a neighbour's light moving through the box both show at the longer wavelength.

### 5.4 The sky estimate is not the cause

A star's brightness is the box minus a sky level estimated from a ring of pixels around it; 0.01 MJy/sr of sky
is 0.22 mJy in the box, 2.2% of a star of 10 mJy. In the first two stars looked at closely (5.6) the sky
estimate differed between the visits by just the amount that would make the change. Over all 72 stars it does
not hold (`changers4.py`): the difference of the sky estimates would make 1% of the change in the middle, with
the wrong sign in 23 stars, and it does not go with the measured change (correlation 0.04). The sky really is
brighter in some seasons, and the ring measures that correctly.

### 5.5 The star's core

| | Gaia lists as variable | Gaia does not list |
|---|---|---|
| Detector 1 changed | 22 | 50 |
| The core changed | 16 | 11 |
| The core held still | 0 | 7 |
| Cannot tell | 6 | 32 |
| Core change as a share of the box change, middle | 0.94 | 0.42 |

By patch: in the six patches away from the Milky Way 15 of 16 stars changed in their core (10 are in Gaia's
list). In the Kepler field, of 56 stars, 12 changed in their core, in 7 the core held still, and 37 cannot be
told. Of the 50 stars that Gaia does not list, 45 are crowded (7% or more of the light of the 5-pixel box lies
outside the 3-pixel box, or the 7-pixel box holds 5% more than the 5-pixel box), and in 39 the light is shared
differently between the boxes in the two visits (by 2% of the star's light or more between the inner boxes, or
3% between the outer ones). Of the 11 that changed in detector 2, the core changed
in 6 and 5 cannot be told.

So there are two ordinary causes. Stars that vary keep their change in the core. Crowded stars lose most of it
there: what changed is the light in the outer part of the box, a neighbour's.

### 5.6 The four stars that showed nothing at the longer wavelength

Picked out after the tally of 5.3 was seen: stars whose longer wavelength is consistent with no change (within
2 s4) and falls at least 2.5 s4 short of 0.44 times the short-wavelength change. Five in all; one is a red
giant that Gaia lists as a long-period variable (Gaia DR3 1282914775789867648). The other four, all in the
Kepler field and all crowded:

| Gaia DR3 | mJy | Box change c5 | Core change c3 | Partner c4 | What the closer look says |
|---|---|---|---|---|---|
| 2129939398090453504 | 9.0 | +9.0 ± 0.8% | +2.2 ± 0.6% | −1.4 ± 1.3% | **Explained: a neighbour's light.** The core held still. In the visit that reads low, the light between the 3- and 5-pixel boxes is 1% of the star's and the 7-pixel box holds less than the 5-pixel box; in the other two visits those are 7.5% and +7%. Gaia has neighbours at 9.6 arc seconds (4% as bright in red light, and bluer) and at 20.6 (4%, very red) |
| 2080586753529546496 | 10.5 | −7.8 ± 0.7% | −3.1 ± 0.7% | +1.9 ± 1.6% | **Mostly a neighbour's light.** The 7-pixel box holds 22% more than the 5-pixel box in every visit; the light between the inner boxes went from 7.0% to 4.2% of the star's. A core change of 3% is left |
| 2086230374917588736 | 9.6 | −5.5 ± 0.9% | −3.5 ± 0.9% | −0.2 ± 0.6% (5 pairs of images) | **Not settled.** The core changed. A very distant red star (parallax 0.09 mas, BP−RP 1.66), so a red giant; such stars vary far more in visible light than in the infrared (*Guess*), as the listed long-period variable above does. Only 8 images in the visit that reads low |
| 2080282635485293696 | 17.2 | −4.8 ± 0.8% | −4.2 ± 1.0% | +0.4 ± 0.9% | **Not settled.** The core changed, more in the blue (−6.4% at 0.78 micrometres, −2.6% at 1.0), and perhaps within the visit (−3.2 ± 1.4% between its two halves). Gaia's astrometry fits a single star badly (RUWE 2.87), which points to a pair; a pair with a hot member would do this (*Guess*) |

Six stars changed more at the longer wavelength than at the shorter (ratio 1.3 to 3.7, each at 3 s4 or more):
Gaia DR3 2132229646450163328, 2074413408070960256, 2087255944386614912, 2077196856105070464 (detector 1) and
2072992422420641792 (−7.0% in detector 2, −26.2 ± 1.8% at 3.8 to 4.4 micrometres), 2081811128449586944 (−6.9%,
−14.0 ± 2.6%). Not looked into; in the first of them the core held still.

## 6. What it rules out, and what it cannot

- As a group, the changes "in one detector alone" are not confined to wavelengths below 1.1 micrometres.
- A swarm with a cutoff between 1.1 and 2.4 micrometres whose cover changed by 4% or more between two visits
  would have been "confined": none of the 76 stars with partner images is, by the rule.
- It cannot settle single stars whose partner images are too noisy (51) or missing (7), nor the two of 5.6.
- A swarm with a cutoff redder than 2.4 micrometres would change detector 4 as well; this test cannot tell it
  from a star that varies.

## 7. Open points

- The two stars of 5.6 that are not settled: a third visit, or an independent record of their brightness.
- The six stars that changed more at the longer wavelength.
- The search lets crowded stars through in the Kepler field: its test for crowding compares a star with the
  middle of its patch, and in that patch the middle is crowded. The 3-pixel box could serve as a check for
  every star: a change, or a cliff, that the core does not show is not the star's.
- The patch reader takes detectors 1 and 2 only. With detectors 4 and 5 read as well, "changed at the short
  wavelengths and not at the long ones, in the same exposures" could be a rule of the search for every star.

## 8. How to reproduce

    cd cutoff
    ../flarestack/.venv/bin/python -I extra/changers2.py kepler north mid cap2 cap3 cap4 cap5 > changers2.txt
    ../flarestack/.venv/bin/python spectra.py batch --list changers_list.txt --out out_changers --det 4,5
    ../flarestack/.venv/bin/python -I extra/changers3.py > changers3.txt
    ../flarestack/.venv/bin/python -I extra/changers4.py > changers4.txt
    ../flarestack/.venv/bin/python -I extra/changers5.py > changers5.txt
    ../flarestack/.venv/bin/python -I extra/look6.py kepler 2129939398090453504

Printouts in the repository: `cutoff/changers2.txt` to `changers5.txt`; the list of stars is
`cutoff/changers_list.txt`.

## 9. Corrections and changes

- **20 Nov, 01:03.** The first version of this note and page version 39 said the 83 were "stars that varied,
  photographed in two states". The core test, run right afterwards, shows that this holds for the stars away from
  the Milky Way and for those in Gaia's list, and that most of the others, in the Kepler field, are crowded
  stars whose neighbours' light moved in the measuring box. Page version 40 says so.
- **20 Nov.** For the first two stars looked at closely, the sky estimate seemed to explain the change. Tested
  on all 72, it does not (5.4). The reading was dropped before it was written anywhere but here.
- **20 Nov.** The plan asked for an independent record such as TESS. SPHEREx's own longer wavelengths, taken in
  the same exposures, and its own smaller box served instead.
- **20 Nov.** The criterion of 5.6 was written after the tally of 5.3 had been seen. The rule of 5.5 was fixed
  before its numbers were looked at, but after 5.3 and after four stars had been looked at closely.

## 10. Sources

- [SPHEREx data archive](https://irsa.ipac.caltech.edu/Missions/spherex.html): the images of all six detectors.
- [Gaia archive](https://gea.esac.esa.int/archive/): the summary of variable stars and their classes, the
  neighbours of single stars, RUWE.
