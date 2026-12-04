# Test 09: the paper argued from the idea's side

| | |
|---|---|
| Idea | 3, colour cutoff |
| Status | round 1 of 5 done; round 2 received, begun and stopped on the owner's word (3 December 2026, 22:08). Not to be taken up again without the owner's word |
| Date | 3 December 2026 |
| Data | saved tables and the saved per-image measurements of tests 02 to 08 (`cutoff/out_patch_*/`), read star by star; nothing downloaded for the counts. One star looked up in the SIMBAD database (five small queries, under 10 kB in all; section 10). Three queries to the Gaia archive failed (its queue for anonymous users was full) |
| Cost | machine time: about 10 minutes (the checks twice over, the figures and the paper once). AI work: one sub-agent (399 thousand tokens in round 1) and this session's checking and writing |
| Tool | `cutoff/extra/advocate/*.py`; printout in `paper-3-color-cutoff/advocate_checks.txt` |
| Result in one line | Round 1: six points, five conceded, one in part. A panel that mirrors the unused light away shows the cliff too, because the telescope does not separate the swarm from its star: for a swarm all around the star the cliff is as deep as for see-through panels; only light mirrored straight back onto the star leaves none. The gap at silicon's cutoff (1.04 to 1.15 micrometres) was searched for the first time, through the offset between the two detectors: no star stands out, and a sharp cliff hiding 15% at 1.11 micrometres would have been found in 91 to 96% of the stars of the six patches. An edge with silicon's gradual shape is found in most stars only from 30% hidden. The star that holds the highest bar, never looked at before, shows a band 0.08 micrometres wide and not a cliff; what the band is, is not known. The 365 brief dimmings set aside as eclipses were never tested as such, except three. |

## 1. Question

Asked by the owner on 29 November: run on the papers of ideas 2 to 4 "the same steps we ran for the first
idea", the first of which is the challenge and defence in rounds (idea 1, test 14; idea 2, test 04). One
sub-agent argues for the idea and challenges the paper `paper-3-color-cutoff/paper.tex`; this session answers
each point with numbers or concedes; five rounds, one per job; the paper is corrected as we go.

## 2. What each reading predicts

Not one test but several; each point below says what was checked and what either side expected. Two of them
are tests in the sense of this section:

- **The star that holds the highest bar** (point 1.3). A cliff with its cutoff at 1.495 micrometres keeps
  everything bluer than the cutoff equally dim. A band of the star's own (or anything else narrow) dims a
  stretch of wavelengths and leaves the light bluer than it alone. The two differ in the light between 1.30 and
  1.42 micrometres, and the saved images can tell.
- **The brief dimmings** (point 1.2). An eclipse dims every colour. A swarm whose cover changed for some hours
  dims only the colours bluer than its cutoff. In one detector both look the same: a run of low exposures at
  neighbouring wavelengths. So the saved measurements **cannot decide** for a single star.

## 3. Data

The result tables of tests 02 to 08 in `cutoff/out_patch_<patch>/` (seven patches), the per-image measurements
`rows.npy` read one star at a time, `cutoff/changers3.txt` (test 06), the saved fake cliffs of test 08
(`fake_cliffs7.npz`), and the Gaia tables saved in `cutoff/data_catalogs/`.

## 4. Method

The advocate (a second instance of the same AI system, sub-agent `a6850c88cd025ca67`) read the paper, the
notes and the code, was allowed small read-only computations, and was told to invent no numbers and never to
argue for a detection. Each of its points was counted again here with scripts of my own before the paper was
changed, and every concession was set against the notes of tests 01 to 08.

New in this test:

- **The search inside the gap** (`extra/advocate/gap_join.py`). The fit of every star has a free offset
  between the two detectors, the "join" (they meet at 1.10 to 1.13 micrometres and do not agree perfectly). A
  cliff with its cutoff inside the gap dims one detector against the other, so it sits in that number, which
  the search stored for every star. Each star's join is judged against the stars of its colour group in its
  patch: score = (join minus the middle of the group) divided by the square root of (own uncertainty squared
  plus the group's spread squared). The bar is set as the paper sets its bars: the highest score of the Kepler
  field plus half a point. Fake cliffs with cutoffs from 1.05 to 1.14 micrometres go through the rules that
  decide whether a star is judged at all (scatter up to 4%, no change between visits, no brief change) and
  then through the score. Planting fake signals in real data is the standard way to measure what a search
  would have found (injection and recovery).
- **Fake edges with silicon's gradual shape through every rule** (`extra/advocate/fake_wafer.py`): the count
  that test 08 (5.7) left open. The light is dimmed by the absorption curve of a silicon sheet 0.2 mm thick;
  the faked star then goes through everything a real star goes through in the standing search, the two checks
  of test 07 included.
- **Reflected light** (`extra/advocate/reflected_light.py`): geometry only, no data. Flat panels that face
  the star, absorb the light bluer than the cutoff and reflect the rest diffusely (as a matt surface does).
  For a swarm all around the star, or in a belt, the light an observer far away receives is summed over the
  whole swarm, since the telescope's measuring box (31 arcseconds) holds all of it.

## 5. Results

### 5.1 Round 1 (3 December; the job fired at 01:37, the Mac then slept until 08:37; the round ran from 09:26 to 10:06)

| Point | What the advocate said | Outcome | What changed |
|---|---|---|---|
| 1.1 | Panels that mirror the unused light away show the cliff too: the measuring box holds the whole swarm, and what panels in front of the star remove, panels beside and behind it send toward us | **conceded** | the paper no longer says the sign exists "only for one of three designs"; section 5.2 |
| 1.2 | SPHEREx did catch dimmings in progress: the 370 stars set aside for a run of low exposures. Only three were ever shown to be eclipses | **conceded** | two sentences of the paper corrected; the reading that would settle it is written down (22 GB, not downloaded); section 5.3 |
| 1.3 | The highest bar (6.9) rests on one star that nobody looked at, and it lowers what the search finds near 1.45 micrometres | **in part** | the star was looked at image by image: a band, not a cliff, cause unknown. The bar stays; what it costs is in the paper; section 5.4 |
| 1.4 | "No star's change is confined to the short wavelengths" hides that the rule could be met in only 8 of 65 stars | **conceded** | the sentence now says so; section 5.5 |
| 1.5 | The paper calls itself blind at silicon's cutoff and untested for silicon's shape, while the numbers to test both are on disk | **conceded, and both run** | a new part of the paper; sections 5.6 and 5.7 |
| 1.6 | Limits wider than measured: "between 0.90 and 1.30 micrometres" contains the gap, and the reddest stars are found far less often | **conceded** | both stated, with a limit for the reddest stars; section 5.8 |

All of the advocate's numbers came out the same when counted again, with one difference of sampling (1.3:
it found one look-alike star with a jump as high, I find two to four, depending on the comparison group).

### 5.2 Point 1.1: panels that mirror the unused light away

*Worked out* (geometry; `reflected_light.py`). The notes and the paper said: a mirror sends the unused light
off our line of sight, so the star looks equally dim in every colour. That treats the swarm as if we watched
it pass in front of the star through a keyhole. We do not: the measuring box is 31 arcseconds wide and holds
the whole swarm. Light that a panel reflects leaves our line of sight but not the box.

| Swarm (15% of each line of sight covered) | Observer | See-through panels | Matt mirrors |
|---|---|---|---|
| all around the star | anywhere | cliff of 15% | cliff of 15%, no dimming at all beyond the cutoff |
| belt within 10° of its plane | in the plane | 15% | 3.7%, under a dimming of 15% in every colour |
| belt within 10° of its plane | 20° to 45° above the plane | none | 2 to 3%, with no dimming |
| belt within 30° of its plane | in the plane | 15% | 9.7% |
| belt within 30° of its plane | 45° to 60° above the plane | none | 5 to 6% |

Checks that the calculation passes: for a full shell the reflected light is the same in every direction and
equals what was taken out; averaged over all directions it always equals the share of the star's light the
swarm takes (energy is conserved); a thin belt follows the simple formula, share × 4/π × cosine of the
observer's latitude. A formula for thick belts was not written into the paper: the simple one is 2 points too
high at 30° and 3 too high for a shell, so the paper quotes computed cases only.

What leaves no cliff: a panel that soaks the unused light up, and a flat mirror that faces its star squarely,
which sends the light back onto the star (all of it when it faces the star exactly, 39% when it is off by a
quarter of the star's apparent width, nothing when off by half the width). A matt surface sends back only 1%
at 10 star radii and 0.002% at the Earth's distance from the Sun.

What this does to the earlier argument. The strongest point against the design was that our own space panels
mirror that light away (Beauchamp 1994: covers that reflect beyond 0.9 micrometres). It now reads the other
way: such covers would put the cliff at 0.9 micrometres, inside the searched range. Held to the same
standard, the other side: for a belt seen from its own plane, which is the geometry of the project's other
ideas, mirrors give mostly plain dimming and a cliff of a quarter of it or less; and the calculation is for
matt surfaces and one reflection only.

### 5.3 Point 1.2: the brief dimmings

*Worked out* (`round1_tables.py`, from `search4_brief.csv` and the saved Gaia tables):

- 370 stars were set aside for a brief change; 365 of them for a run of low exposures. The strongest run is
  19.2% deep in the middle (half of them between 12.7% and 27.2%, the deepest 60.5%).
- Gaia lists 123 of the 370 as eclipsing pairs. 214 are not in Gaia's table of variable stars at all; 18 are
  listed as Sun-like variables, 11 without a class, 4 as other kinds.
- Three were checked against TESS (stars A, B and C of the paper). For the rest, "an eclipse" was a reading
  that test 04 itself called a guess (5.6).
- The strongest run lies in the bluer detector in 149 stars and in the redder one in 209 (7 across the
  join). A population of swarms with cutoffs between the two detectors would put more runs into the bluer
  one. It is the other way round, by more than chance gives for an even split (0.2% of cases, two-sided
  binomial test, the standard test for a share). So there is no sign of such a population. For a single star
  it is **not settled**: both readings give a run of low exposures in one detector.

What would settle it: the partner detector (2.4 to 4.4 micrometres), exposed in the same seconds. A dimming
that is absent there would be confined to the short wavelengths. Those images are not on disk: about 22 GB to
read and about three and a half hours of machine time for 365 stars (test 06 read 5.1 GB in 48 minutes for
83 stars). **Not downloaded: it needs the owner's yes.**

### 5.4 Point 1.3: the star that holds the highest bar

Gaia DR3 2080277241006333568, in the Kepler field: score 6.4 at 1.49 micrometres, a fitted cliff of
13.6 ± 1.1%. Tests 02, 04 and 05 list it as "a red star" and go on. By construction it cannot be above its
own bar, so no rule ever forced a second look.

*Worked out* (`star_look.py`, `star_ratio.py`, `giants_check.py`; its 118 images):

- **The jump is in the images.** Just below 1.495 micrometres the star gives 93.2 mJy (7 images), just above
  108.3 (9 images): +16.2%, or +15.4% beyond the local slope. In the first visit +16.2% (3 and 6 images), in
  the second +12.3% (2 and 2); the third has two images below (93 and 97 mJy) and one above (110). The
  3-pixel core shows the same (+15.9%) and so does the 7-pixel box (+16.0%): no neighbour. The images lie at
  different places on the detector in each visit. The brightness does not depend on how the star sits on the
  pixels, so it is not the detector near its overflow.
- **Rare, not unique.** By the same measure, stars of its colour and brightness rise by 3.0% there, with a
  spread of 3.1%. Of 2,805 stars of its colour, 4 rise as much; of 1,852 of its colour and luminosity, 2
  (0.1%). The spread is what 2% of noise per image gives with so few images per bin; the star is not noise,
  since it repeats in three visits.
- **A band, not a cliff.** Set against the middle spectrum of the giants of its colour, image by image: from
  1.30 to 1.42 micrometres the star is +2.2 ± 0.6% (11 images), from 1.42 to 1.495 it is −1.5 ± 0.9% (7),
  from 1.495 to 1.62 it is +4.0 ± 1.0% (11). A cliff keeps everything bluer than the cutoff equally dim, so
  the first two stretches would be alike. They differ by 3.7 ± 1.1% (3.4 standard errors), and the first
  differs from the third by only 1.8 ± 1.2%. So the star has a dip about 0.08 micrometres wide and 4 to 6%
  deep, and the fit took the dip's red edge for a cliff. The fit itself says the same: at trial cutoffs of
  1.41 to 1.45 micrometres it finds −7 to −8% (the dip's blue edge).
- **What the dip is, is not known.** Three ordinary readings were tried and each fails or finds no support:
  - *A hot star behind dust*, like the star that held the first bar in test 04: hot stars show no step near
    1.49 micrometres (4,121 hot stars of the Kepler field: middle −0.1%, none with 8% or more).
  - *A band that all luminous giants have*, judged in a group that is mostly dwarfs: giants of its colour
    rise by 3.0% there and dwarfs by 2.0%. Too small a difference to explain 15%.
  - *A star rich in carbon*, whose bands near 0.92, 1.09 and 1.41 to 1.50 micrometres would fit the dip
    (*not looked up*, from memory): the catalogues give no support. *Known* (SIMBAD, section 10): the star is
    KIC 9604360, listed as a red giant, type K1 from a LAMOST spectrum, with 4,294 K, log g 1.85 and metal
    content −0.28 from the APOGEE survey, and it sits in samples of ordinary giants. Gaia's own list of carbon
    stars could not be asked (the archive's queue was full).

So: looked at, listed in the paper, shape against a cliff at 3.4 standard errors, cause open. No claim.

**The bar.** *Worked out* from the saved fake cliffs (`round1_tables.py`): the bar of the fourth zone, 6.9,
is this star's score plus half a point; the six other patches reach 5.2 to 5.5 there, and the next star of
the Kepler field 5.85. With the next star in its place the bar would be 6.35, and a cliff hiding 15% near
1.45 micrometres would be found in 81 to 93% of the stars of the six patches (paper: 71 to 89%), one hiding
10% in 17 to 34% (8 to 19%). With the six patches' own highest plus half a point (6.0): 86 to 96% and 26 to
43%. In part only, because the bar was left where the search's rule puts it: a bar moved after looking at
the star that holds it would be one more rule written after the fact. The paper now gives both numbers.

### 5.5 Point 1.4: the changes between visits

*Worked out* (`round1_tables.py`, from `cutoff/changers3.txt`). Test 06's rule for "confined to the short
wavelengths": the change in the partner detector plus twice its uncertainty is at most a quarter of the
change in the detector that changed.

- Of the 65 stars that changed in the bluer detector alone and have partner images, the rule could be met in
  8, even if the partner had not changed at all: in the other 57 the partner's uncertainty is too large.
- Verdicts: 23 "the light changed there too", 42 "cannot tell", 0 "confined". 28 of the 65 are within two
  uncertainties of no change in the partner.
- As a group the stars did change at the longer wavelength: in the same direction in 60 of 65. If nothing
  had changed there the direction would be a coin toss, and 60 or more of 65 alike has a probability of
  2 in 10 million million (binomial). The middle ratio is 0.44.

So "no star's change is confined" was true and said too much: for most single stars the data could not have
shown it. The group result stands.

### 5.6 Point 1.5, first half: inside the gap

*Worked out* (`gap_join.py`; 434,176 judged stars; fakes in 1,000 judged stars per patch).

The join of ordinary stars: the middle of a colour group lies between −3.4% and +0.2% in the six patches
(−4.0 to −2.4% in the Kepler field); within a group it spreads by 1.1 to 1.8% (Kepler: 1.4 to 2.3%); a
star's own uncertainty is 1.2 to 1.4% in the middle.

| | Six patches (271,791 stars) | Kepler field (162,385) |
|---|---|---|
| Join 6% or more above its group | 70 | 423 |
| 8% or more | 4 | 64 |
| 10% or more | 0 | 9 |
| Highest score | 4.1 | 4.3 |

Bar, set as in the paper (highest score of the Kepler field plus half a point): 4.8. **No star of the six
patches reaches it.** The other side, which no swarm gives, is as full: 76 stars 6% or more below their
group in the six patches.

Share of stars in which a sharp fake cliff is found (six patches, lowest to highest patch | Kepler field):

| Light hidden | 1.05 µm | 1.07 | 1.09 | 1.11 | 1.13 | 1.14 |
|---|---|---|---|---|---|---|
| 8% | 1–3 \| 1 | 5–10 \| 3 | 7–10 \| 3 | 11–16 \| 4 | 2–5 \| 0 | 1–2 \| 0 |
| 10% | 5–10 \| 7 | 21–33 \| 16 | 28–33 \| 16 | 40–50 \| 22 | 16–24 \| 9 | 8–12 \| 4 |
| 15% | 28–43 \| 35 | 67–81 \| 59 | 77–82 \| 60 | 91–96 \| 76 | 72–82 \| 57 | 52–63 \| 36 |
| 20% | 50–68 \| 60 | 86–94 \| 84 | 92–94 \| 85 | 98–99 \| 93 | 92–97 \| 84 | 81–87 \| 64 |
| 30% | 74–88 \| 83 | 95–98 \| 96 | 97–99 \| 96 | 99–100 \| 96 | 97–99 \| 93 | 93–96 \| 84 |

A cliff hiding 15% lifts the join by 16 to 17% in the middle when its cutoff is at 1.07 to 1.13 micrometres,
and by 7% at 1.05. What keeps fakes from being found is their score, and for cutoffs at the edges of the gap
the scatter rule (11 to 13% of fakes hiding 15% at 1.05 and 1.14 micrometres); the rules against changes set
none aside.

What this is and is not. It is a search with fakes through the rules that decide whether a star is judged.
It has no second check (the star's core, visit by visit), and none was needed for the result, since no star
reached the bar. The stars at the top were not looked at one by one. It is less sharp in the Kepler field.

### 5.7 Point 1.5, second half: an edge with silicon's shape

*Worked out* (`fake_wafer.py`; 400 judged stars per patch, hot stars left out; every rule applied). The sheet
of 0.2 mm absorbs 96% at 0.95 micrometres, 72% at 1.00, 28% at 1.05 and 7% at 1.10 of what it absorbs at 0.76.

| Light hidden where the sheet is opaque | 10% | 15% | 20% | 30% | 40% | 50% |
|---|---|---|---|---|---|---|
| Found, six patches (lowest to highest patch) | 0–2% | 10–24% | 42–58% | 86–95% | 82–90% | 68–77% |
| Found, Kepler field | 1% | 13% | 38% | 81% | 84% | 78% |
| Six patches: score above the bar before the other rules | 1% | 17% | 52% | 95% | 100% | 100% |
| Six patches: thrown out by the check on the images next to the cutoff | 0% | 0% | 0% | 3% | 10% | 17% |
| Six patches: scatter above 4% even with a cliff | 0% | 0% | 0% | 0% | 4% | 10% |

The fit puts such an edge at 1.01 micrometres and gives about half of its depth (9% for 20% hidden, 14% for
30%). Deep edges are found less often than middling ones, because two rules that were built for sharp cliffs
throw some out: that is a cost of those rules for exactly the shape the idea's own material has. A sheet ten
times thinner was not run again; by test 02 it is never found.

### 5.8 Point 1.6: limits wider than measured

*Worked out* (`round1_tables.py`, saved fakes by colour group).

- The paper's sentence "a sharp step of 15% between 0.90 and 1.30 micrometres would have been found in about
  376,000 stars" covered the gap by its wording. It now says "outside the gap", and the gap has its own count
  (about 371,000 at 1.11 micrometres).
- Share found by colour group, six patches together, cliff hiding 15%, cutoffs 0.90, 0.98, 1.20, 1.30
  micrometres: groups 1 to 19 between 93 and 100%; **group 20, the reddest twentieth (Gaia colour above 1.7
  to 1.8): 59%, 79%, 60%, 79%**; a cliff hiding 10% at 1.20 micrometres: 2%. In the Kepler field the reddest
  group finds 32% at 0.90. What keeps them from being found is the score alone: the reddest group spans
  colours from 1.8 to 4.6, and its own steps spread widely (test 08, 5.5).
- As limits (no star with a cliff; 95%, 3.0 divided by the number of stars in which it would have been
  found): all stars, fewer than one in about 100,000 (paper, unchanged); the reddest twentieth, 21,415 stars,
  found in about 10,000: fewer than **one in 3,300**. Thirty times weaker, for the stars of which the idea's
  own note says that most of their light lies beyond silicon's cutoff.

### 5.9 Round 2 (3 December, from 21:52): received, begun, and stopped on the owner's word at 22:08

The owner wrote "stop other papers" while the advocate's points were being counted again. **The paper was not
changed in this round.** What is here is the state at the stop, so that the round can be picked up; nothing
below has been answered concede / in part / refuse.

| Point | What the advocate said | Counted again? |
|---|---|---|
| 2.1 | A belt of mirrors shows the full cliff. The paper's 3.7% under a dimming of 15% is for matt surfaces; a coated cover is a mirror. A flat mirror that is a little off sends the star's image past the star and out through the far side of the belt, so an observer in the plane gets back from the far side what the near side took | **yes, and it holds** (`mirror_belt.py`, below) |
| 2.2 | A cover reflects a band of finite width; if the panel soaks up the rest, the star shows a bright band and not a cliff, and the search was tested with plain cliffs only | **yes** (`fake_band.py`, below); not answered |
| 2.3 | Star H is cleared in the paper by a check that fails near the blue end; a comparison without any fit exists and also clears it (H lies 1.6 spreads low where a real cliff would lie 7.3 low) | no |
| 2.4 | Silicon's shape is searched with the wrong shape of fit; a fit with silicon's own shape exists (`step.silicon_fit`) and is saved for part of the Kepler field; with it fake edges are found in 29, 61, 94% at 15, 20, 30% hidden, against 13, 38, 81% | no |
| 2.5 | The limits count judged stars, 62% of the stars listed (53% in the Kepler field); "what is not" does not name the 71,132 crowded stars | no |

The advocate also checked, and did not raise: stars known to be eclipsing pairs split 59 to 60 between the two
detectors, so the even split assumed in 5.3 stands.

**2.1, counted again** (*Worked out*; `mirror_belt.py` follows single photons, any number of reflections; 15%
of every line of sight covered; "step" for an observer in the belt's plane):

| Belt within 10 degrees of its plane | Step in the plane | Outside the belt's latitudes |
|---|---|---|
| matt surfaces | 3.5% under a dimming of 15% (round 1: 3.7%) | 2 to 3%, no dimming |
| mirrors that face the star squarely (off by under 0.1 degrees) | none: the light goes back onto the star | none |
| mirrors off by 0.3 to 2.5 degrees | 12.9% counting one reflection, **14.8% counting all**; no dimming beyond the cutoff | none |
| mirrors off by 2.5 to 5 degrees | 13.2% | 4% just outside |
| mirrors off by 5 to 10 degrees | 8.2% | 3 to 6% up to 25 degrees |
| mirrors off by 10 to 20 degrees | 3.5% | 2 to 5% up to 45 degrees |

A belt within 30 degrees gives 14.6 to 15.0% anywhere inside it for mirrors off by 0.3 to 2.5 degrees (matt:
9.1%). Checks the calculation passes: all around the star both surfaces give the full 15% and lose nothing;
matt surfaces in a belt agree with round 1. The advocate's 13.0% and 15.0% are confirmed. Why it works: a
panel has no reason to face its star more exactly than a few degrees (the loss of power is under half a
percent), and to send the light back onto the star it would have to be exact to a quarter of a degree. So for
mirror-like covers the belt seen from its own plane, which round 1 called the least favourable case, shows
nearly the full cliff. **Still to go into the paper:** section 2, "what is not" in the discussion, and the
limitation on reflectors all say the opposite for belts.

**2.2, counted again** (*Worked out*; `fake_band.py`, every rule, 400 stars per patch; the band starts at 0.90
micrometres; share of stars in which it is found, lowest to highest of the six patches | Kepler field):

| Red end of the band | 15% hidden | 20% | 30% |
|---|---|---|---|
| none: a plain cliff (control) | 95–98 \| 82 | 98–100 \| 96 | 100 \| 99 |
| 1.40 micrometres | 49–65 \| 35 | 57–72 \| 40 | 57–72 \| 39 |
| 1.25 micrometres | 48–68 \| 40 | 42–58 \| 30 | 19–31 \| 18 |
| 1.00 micrometres | 95–98 \| 90 | 68–76 \| 76 | 48–70 \| 70 |

So a band is found about half as often as a plain cliff, and a deep band less often than a shallow one,
because the rule on scatter throws it out. The advocate's own count (71 to 73% at 15%, without three of the
rules, 150 stars of one patch) is of the same kind and a little higher. Where the covers of real panels end
their reflection we do not know; the red ends are free numbers.

**Two leftovers of round 1, cleared before the stop:**

- KIC 9604360, the star behind the highest bar: Gaia's list of carbon stars does not hold it, and Gaia's own
  class for it is K (asked on 3 December, three small queries). So the reading "a star rich in carbon" has
  no support from Gaia either. The dip stays unexplained.
- The paper's sentence "half of all hot stars show a step of 5% or more near 0.86 micrometres" says more than
  the count behind it (test 03, the part on star E, which gives a middle value). Counted (`hot_step_count.py`):
  of the stars bluer than BP−RP 0.25 in the six patches away from the Milky Way, 221 of 444 do (50%); in the
  Kepler field 106 of 493 (22%); of the search's hot group, which also holds stars that Gaia classes as hot,
  234 of 1,829 (13%) and 249 of 4,108 (6%). Among cooler stars of nearly the same colour: 3 of 12,763 away
  from the Milky Way, 32 of 12,118 in the Kepler field. **The sentence in the paper is not yet corrected.**

## 6. What it rules out, and what it cannot

- Stands after round 1: no star with a steady sharp cliff of 15% or more at cutoffs from 0.90 to 1.30
  micrometres, **now including the gap** from 1.07 to 1.13 micrometres (67 to 96% of the stars of the six
  patches; 91 to 96% at silicon's 1.11).
- New: an edge with the shape of a silicon sheet 0.2 mm thick would have been found in 86 to 95% of the stars
  of the six patches if it hides 30%, in about half if it hides 20%, and hardly ever below that.
- New: the result speaks about panels that mirror the unused light away as well, when the swarm surrounds its
  star. It does not speak about panels that soak the light up, mirrors that send it back onto the star, or
  (for mirrors) belts seen from their own plane beyond a fraction of the dimming.
- Weaker than the paper said: the reddest twentieth of the stars (one in 3,300, not one in 100,000); cutoffs
  near 1.45 micrometres, where one star holds the bar up.
- Cannot rule out: that some of the 365 brief dimmings are confined to the short wavelengths (not tested);
  that single stars among the 65 that changed between visits changed at the short wavelengths only (42 cannot
  tell).
- The star that holds the highest bar is not a cliff by its shape (3.4 standard errors) and is not explained.

## 7. Open points

- **KIC 9604360** (Gaia DR3 2080277241006333568): what is the dip at 1.42 to 1.50 micrometres? Ways to find
  out, none on disk: Gaia's list of carbon stars (one small query, when the archive answers); a spectrum of
  the star at these wavelengths from another instrument (APOGEE starts at 1.51 micrometres); the SPHEREx
  archive's own measurement of the star as a cross-check of ours.
- **The 365 brief dimmings**: the partner detector, about 22 GB and three and a half hours. The owner's yes.
- **The gap search**: a second check for stars above the bar (core, visit by visit) before it is called a
  standing search; a look at the stars at the top; why the Kepler field has so many more high joins (crowding,
  probably: not tested).
- **Gradual edges**: thinner sheets and other materials; a fit with the edge's own shape, which would find it
  at its full depth (plan, point 4).
- **Mirrors**: surfaces that are neither flat nor matt; swarms dense enough to shadow themselves.
- **The idea's own notes and the page** said that only see-through panels show the cliff. The notes are
  corrected (section 9). The page still says it, with a judgement of 30% for "would builders really do it":
  the page waits for the owner's word.
- **The title** of the paper ("... That Let Unused Light Pass") no longer covers all the designs that show
  the sign. For the title step, after the debate.
- Not raised by the advocate, noticed on the way: a cutoff redder than 1.05 micrometres does not shift Gaia's
  colour at all (both of Gaia's colour bands lie bluer), so the paper's limitation about the colour shift
  applies only to cutoffs bluer than that. Left for a later round.
- Also noticed on the way: the paper says that half of all hot stars show a step of 5% or more near 0.86
  micrometres. A count on the hot group of the Kepler field (4,121 stars, hot by colour or by Gaia's class)
  gives 6% at the trial cutoff 0.86 (`star_ratio.py`). The paper's number probably counts stars that are hot
  by colour alone (test 03, the part on star E: 308 stars bluer than 0.25) or the highest step between 0.84 and 0.88; the
  count it came from was not found in the time of this round. To be traced in round 2.

## 8. How to reproduce

    cd cutoff
    for c in "round1_tables.py" "star_look.py kepler 2080277241006333568 1.495" \
             "star_ratio.py kepler 2080277241006333568 1.495" "giants_check.py kepler 2080277241006333568 1.495" \
             "gap_join.py 1000" "fake_wafer.py 400 200" "reflected_light.py"; do
      ../flarestack/.venv/bin/python -B extra/advocate/${=c}        # zsh; in bash write $c
    done

About four minutes. The printout is `paper-3-color-cutoff/advocate_checks.txt`. The random choices are fixed,
so the numbers repeat exactly. The advocate's own scripts were in the session's scratch folder and are not kept.

## 9. Corrections and changes

- **3 Dec, point 1.1.** The idea's README, the paper and tests 01 to 08 took a panel that mirrors the unused
  light away to leave no cliff ("a mirror sends that light off our line of sight too, and the star then looks
  equally dim in every colour"). Wrong for a telescope that does not separate the swarm from its star (5.2).
  Corrected in the README and the paper. The page was not touched.
- **3 Dec, point 1.2.** The paper said that the 370 stars show "how an eclipse appears" and that no dimming
  was seen by SPHEREx in progress. The first was a reading tested on three stars, the second was wrong for
  brief dimmings. Both sentences changed.
- **3 Dec, point 1.5.** Tests 02 to 08 and the paper called the search blind from 1.04 to 1.15 micrometres.
  True of the fit; the stored joins see a sharp cliff there (5.6). Test 08 (5.7) left open how often an edge
  with silicon's shape clears a bar: counted now (5.7 here).
- **3 Dec, my own slips in this round.** A first printout of the checks lost five of seven scripts to a
  quoting mistake in the shell loop (seen at once, run again). Two readings of the star that I formed while
  looking (a hot star behind dust; a band of all giants) were put to a count before they were written
  anywhere, and both failed; a third (a carbon star) rests on band positions from memory and found no support
  in the catalogues. None of the three is in the paper as an explanation.

## 10. Sources

- [SIMBAD](https://simbad.harvard.edu/simbad/sim-id?Ident=KIC+9604360) (the database of the Strasbourg data
  centre, asked through its Harvard mirror on 3 December 2026; the Strasbourg address answered "page
  unavailable"): the record of 2MASS J19503165+4616097 = KIC 9604360 = Gaia DR3 2080277241006333568. Object
  type red giant; spectral type K1IV, credited to Frasca and others 2016 (LAMOST spectra of Kepler targets);
  eight sets of temperature, gravity and metal content from the literature, among them 4,294 K, 1.851 and
  −0.2751 credited to the seventeenth data release of the Sloan surveys (APOGEE); twelve papers listed, all
  surveys of many stars. Only the database's tables were read, not the papers.
- [Beauchamp 1994](https://ntrs.nasa.gov/citations/19950014109), the record's summary, as opened on
  20 November for the idea's README: covers that reflect "the near infrared energy (above 900 nm)".
- Everything else is from this project's own saved tables.
