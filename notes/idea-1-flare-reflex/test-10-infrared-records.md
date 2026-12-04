# Test 10: the heat glow, what infrared records exist and what they can show

| | |
|---|---|
| Idea | 1, flare reflex |
| Status | done, open (the third sign of the idea stays untested; the records that exist cannot test it) |
| Dates | 19 and 20 November 2026; the prediction of sections 5.10 and 5.11 and the flare's own light of section 5.12 on 23 November |
| Data | For the eight flagged stars: the AllWISE catalogue and every single exposure of the WISE and NEOWISE surveys (536 to 1,302 good exposures per star, 2010 to 2024), from the NASA/IPAC Infrared Science Archive. For TIC 176980970 also 1,047 measurements on SPHEREx images (May 2025 to October 2026) and 546 comparison stars from the Gaia Catalogue of Nearby Stars |
| Cost | expected: minutes, a few MB. Real: archive queries about 4 minutes, 0.9 MB kept; SPHEREx 311 s, 447.7 MB read and not kept; no money |
| Tool | `flarestack/extra/infrared.py`, `flarestack/extra/infrared_colours.py`, `cutoff/spectra.py` |
| Result in one line | No infrared measurement exists inside the hours of the step for either open star. Of 280 big flares of the eight flagged stars, 2 have one infrared exposure in the 8 hours after the peak, and one exposure is good to 1.5 to 4% where the largest drop a swarm of this size could cause is about 1%. The steady 12-micrometre brightness of TIC 176980970 is ordinary for its kind (+3%, spread 4.5%), which speaks against cool panels and says nothing about hot ones. |

## 1. Question

Asked by the user on 19 November: the idea names three signs, and the third is a drop in the star's heat glow
while the step lasts. None of the flagged stars was checked in the infrared, and the page no longer mentioned
it. Is that for lack of data? For the star that is still open, which data exist, do they fall in the right
hours, and what would be needed, from whom?

Until today the only trace was one line in the [README](README.md) ("The third prediction, the heat glow, has
not been tested") and a line in its list of next steps.

## 2. What each reading predicts

How big the heat glow would be (*Worked out*, `extra/infrared_colours.py`). A swarm that takes a share of the
star's output gives it back as heat. Panels are treated as ideal glowing bodies at one temperature, and the
swarm as equally thick in all directions, so that the share it takes equals the share it blocks on our line of
sight, the height of the step. Heat glow as a share of the star's own brightness at each wavelength:

| TIC 176980970 (3,257 K), step 0.15% | 3.4 µm | 4.6 µm | 7.7 µm | 10 µm | 12 µm | 22 µm |
|---|---|---|---|---|---|---|
| panels at 1000 K | 0.7% | 1.2% | 2.4% | 2.9% | 3.2% | 4.1% |
| panels at 600 K | 0.3% | 1.2% | 4.7% | 7.2% | 9.1% | 15% |
| panels at 300 K | 0.0% | 0.1% | 3.2% | 9.6% | 17% | 59% |

| KIC 6219880 (5,842 K), step 0.017% | 3.4 µm | 4.6 µm | 7.7 µm | 10 µm | 12 µm | 22 µm |
|---|---|---|---|---|---|---|
| panels at 1000 K | 0.3% | 0.6% | 1.4% | 1.7% | 2.0% | 2.5% |
| panels at 600 K | 0.1% | 0.6% | 2.7% | 4.3% | 5.5% | 9.2% |
| panels at 300 K | 0.0% | 0.1% | 1.8% | 5.7% | 10% | 37% |

- **A swarm with the reflex.** Steady heat glow of that size. While the panels are edge-on they take almost
  nothing, and a thin sheet cools within seconds (0.04 s for 5 g per square metre, 7 s for 1 kg per square
  metre, at 600 K; *Worked out*). So for the hours of the step the heat glow falls by up to its full size:
  about 1% at 3.4 and 4.6 micrometres, several percent to tens of percent from 8 to 22 micrometres. If only
  part of the swarm turns, less.
- **An ordinary afterglow** (the more likely reading, *Guess*). No steady heat glow beyond the star's own, and
  no change in the infrared in the hours after a flare.
- **Dust.** Steady heat glow, and more of it after a flare.

At 3.4 and 4.6 micrometres, the only wavelengths with repeated measurements, the readings differ by about 1%.
A measurement coarser than that cannot tell them apart.

## 3. Data

- **AllWISE catalogue** (*Known*): each star's brightness at 3.4, 4.6, 12 and 22 micrometres, averaged over
  the exposures of 2010.
- **Single exposures** (*Known*): the WISE survey of 2010 and early 2011, and NEOWISE from December 2013 to its
  end. The survey ended on 31 July 2024 and the last data were published on 14 November 2024. Our lists for the
  two open stars hold no exposure between November 2010 and February 2014. NEOWISE measured at 3.4 and 4.6
  micrometres only.
- **SPHEREx images** (*Known*): 1,081 images cover TIC 176980970, from 24 May 2025 to 2 October 2026; 1,047
  could be measured, 816 of them with a clean box. Each image shows the star at one wavelength between 0.74
  and 5.0 micrometres.
- **Gaia Catalogue of Nearby Stars** (*Known*): for the comparison in 5.4.
- **Flare times**: the peaks of the big flares the search used, from each star's saved result file.
- **Other telescopes**: the MAST archive lists nothing from JWST, Hubble or Spitzer within 36 arc seconds of
  either open star (asked on 19 November; for TIC 176980970 only TESS products and one GALEX image).

## 4. Method

`extra/infrared.py` asks the archive for the star's catalogue entry and for every single exposure within 3 arc
seconds, keeps exposures of good quality (frame quality above 0, outside the radiation belt, no moonlight
flag), and lists those within 12 hours of each flare peak. Flare peaks are barycentric and exposures are in
UTC; the two differ by up to 9 minutes, which does not matter here.

`extra/infrared_colours.py` compares a star's infrared colours with stars of the same kind: same Gaia colour
(BP−RP within 0.05), same absolute brightness (within 0.75 magnitudes), a well-behaved Gaia solution (RUWE
below 1.4) and a 12-micrometre measurement good to 0.06 magnitudes or better. It needs the star to lie within
about 100 parsecs, which holds for TIC 176980970 only among the two open stars.

`cutoff/spectra.py star` measured TIC 176980970 on the SPHEREx images, as in idea 3.

## 5. Results

### 5.1 Do the exposures fall in the right hours?

| Star | Where it stands on the page | Good single exposures, 2010 to 2024 | Big flares the search used | With an exposure in the 8 hours after the peak |
|---|---|---|---|---|
| TIC 176980970 | open | 1,302 in 24 visits | 14 | 1 (at 7.9 h) |
| KIC 6219880 | open | 536 in 23 visits | 15 | 0 |
| TIC 420113351 | explained, afterglow | 857 in 24 visits | 18 | 1 (at 1.3 h) |
| TIC 270491761 | fell away | 816 in 23 visits | 12 | 0 |
| TIC 159510452 | fell away | 824 in 23 visits | 15 | 0 |
| KIC 6290811 | explained, afterglow | 561 in 23 visits | 32 | 0 |
| KIC 7838383 | explained, pulsating | 536 in 23 visits | 124 | 0 |
| KIC 3626325 | explained, pulsating | 555 in 22 visits | 50 | 0 |
| all eight | | 5,987 | 280 | 2 |

- **TIC 176980970.** A visit lasts 9.4 days (the star is 5.9 degrees from the pole of the ecliptic, where the
  survey's strips overlap) and holds about 51 exposures, twice a year. Its 14 big flares fell between 22
  November 2018 and 6 March 2025; the last three came after the survey had ended. One flare, on 4 February
  2023, has an exposure 7 hours 52 minutes after its peak. In half-hour averages over the 14 flares the extra
  light ends between 7 h 15 min and 7 h 45 min (5.8), so this exposure came about 20 minutes too late. No
  exposure lies inside the hours of a step.
- **KIC 6219880.** Its 15 flares fell between August 2009 and December 2012. The survey looked at the star in
  the first days of May and the last days of October 2010, and not again until May 2014. The nearest flares
  were on 4 April and 7 December 2010.

### 5.2 The two exposures

Against the middle of the same visit (*Worked out*):

| | 3.4 µm | 4.6 µm |
|---|---|---|
| TIC 176980970, 7 h 52 min after the peak | +0.3% (own error 1.5%) | −0.4% (1.8%) |
| TIC 420113351, 1 h 16 min after the peak | −2.6% (1.4%) | −1.5% (1.4%) |

The four exposures of TIC 420113351 in the 12 hours before that flare range from −2.4% to +2.6%, so its
exposure after the flare is within the ordinary scatter. Both say nothing. (An exposure of TIC 176980970 at 11.0
hours reads −6.4% at 3.4 micrometres and +0.5% at 4.6; one band alone, after the step, not looked into.)

### 5.3 Precision against the size of the signal

One exposure of TIC 176980970 is good to 1.7% (3.4 µm) and 1.8% (4.6 µm) by its own error bar, and exposures
scatter by 1.4% and 1.9% within a visit. For the eight stars the figures run from 1.5 to 4.3% (printout). The
largest drop a swarm behind the step could cause there is 0.7% and 1.2% (section 2). So even an exposure in
the right hour would not have shown it. Averages of whole visits scatter by 0.5% and 1.2% from visit to visit.

### 5.4 Is there a steady heat glow? TIC 176980970

Against 546 red dwarfs of the same Gaia colour and absolute brightness (*Worked out*; colours in magnitudes):

| Colour | The star | Middle of its kind | Spread | The star is |
|---|---|---|---|---|
| K − 3.4 µm | +0.069 | +0.135 | 0.028 | 2.3 spreads bluer |
| 3.4 − 4.6 µm | +0.199 | +0.164 | 0.028 | 1.2 spreads redder |
| 3.4 − 12 µm | +0.363 | +0.330 | 0.047 | 0.7 spreads redder |

At 12 micrometres the star is 3.1% brighter than the middle of its kind, where the spread is 4.5%: ordinary.
It is not detected at 22 micrometres.

What a swarm that takes 0.15% would add at 12 micrometres, against that:

| Panels at | Would add | Where that would put the star | Where the star is |
|---|---|---|---|
| 1000 K | 3.2% | 0.7 spreads above the middle | exactly there |
| 600 K | 9.1% | 2.0 spreads above | 1.3 spreads below that |
| 300 K | 17% | 3.7 spreads above | 3.0 spreads below that |

So a swarm of panels near room temperature is unlikely, one of panels at 600 K is not settled, and one of hot
panels predicts exactly what an ordinary star shows: not settled. All three lines assume a swarm equally thick
in all directions.

The K colour is off in the other direction (the star is 6% fainter at 3.4 micrometres, against K, than its
kind). K was measured about ten years before the rest, and the star is spotted and turns in 14.7 hours; not
looked into.

### 5.5 The other stars' colours

From the AllWISE catalogue (*Known*); 12 µm signal to noise in brackets.

| Star | 3.4 − 4.6 | 3.4 − 12 | 3.4 − 22 | Note |
|---|---|---|---|---|
| KIC 6219880 (5,842 K) | −0.036 | +0.108 ± 0.096 (11) | not detected | A star of this temperature has about −0.04 at 12 µm, so it is 0.15 ± 0.10 above: nothing. A swarm behind its step would add 2 to 10% (0.02 to 0.11 magnitudes): cannot be tested |
| TIC 420113351 | +0.022 | +0.170 (38) | +0.58 (3.5) | |
| TIC 270491761 (3,365 K) | +0.121 | +0.271 (36) | +0.55 (2.5) | |
| TIC 159510452 (3,387 K) | +0.152 | +0.266 (25) | not detected | |
| KIC 6290811 (3,546 K) | +0.039 | +1.207 (15) | +3.44 (4.6) | **Far too bright at 12 and 22 µm for a red dwarf**: more than twice and more than ten times what its 3.4 µm brightness leads to expect. The catalogue marks the source as not point-like, so the extra light may belong to something else in the beam. Not followed up |
| KIC 7838383 | −0.020 | not detected | not detected | |
| KIC 3626325 | −0.005 | +0.247 (30) | +1.28 (4.0) | About 0.3 magnitudes above a hot star's own colour at 12 µm. Not followed up |

KIC 6290811 is the star whose extra light grows with the flare (test 05, section 5.3). If the infrared excess
is its own, it has warm material around it, and material that simply sits there answers a bigger flare with
more light. That fits the reading it already has. It is not evidence for or against a swarm.

### 5.6 SPHEREx and TIC 176980970

The star is photographed every few days, a handful of wavelengths at a time. Our lists hold one big flare in
that period, on 4 January 2026 (the largest of all, 756 s of equivalent duration; TESS's record after it is
too short for the search's long window). SPHEREx images lie 14.7, 11.4 and 4.9 hours before its peak and none
in the 24 hours after. One measurement beyond 3.85 micrometres is good to 1.8 to 2.9% by its own error and
scatters by 3.0 to 4.3% against its neighbours in wavelength: too coarse for a 1% change in any case.

Checked on 20 November with every flare kept (not only the ones the search used): since SPHEREx began, TESS
watched the star for 155 days, up to 4 January 2026, and saw 12 flares. That one is the only big one. The
other 11 have equivalent durations of 8 to 69 s, below the 71 to 114 s at which the extra light sets in.
SPHEREx has images within 12 hours after four of the small ones (for example 6.9 hours after a flare of 31 s,
at 4.70 and 4.73 micrometres). The step does not follow small flares, so they say nothing.

### 5.7 What could deliver the test

What is needed: the star's brightness at a wavelength where the swarm's heat glow is large, measured to a few
tenths of a percent every few minutes through a big flare and the 8 hours after it, with the flare recorded in
visible light at the same time.

- **JWST** is the only telescope that can do this today (*Guess*; we know of no other). Its mid-infrared
  instrument held 0.005% at 7 to 8 micrometres on a bright star (*Known*, Bouwman and others 2023). At 7.7 to 12
  micrometres the drop would be 2 to 17% of this star's light (section 2).
- **Why it will not happen for this star.** Its big flares come once in 45 to 65 days (20 in 903 days of data,
  14 of them used). JWST's fastest answer to an alert is "less than 3 days" (*Known*), and the step lasts 7
  hours. So the telescope would have to be staring already, for weeks. The star could be watched about 302 days
  a year (*Worked out*; it lies 5.9 degrees from the pole and the zone JWST can always see reaches 5 degrees,
  *Known*).
- **What is realistic.** One short JWST measurement at 5 to 21 micrometres, with no flare needed, would fix the
  steady heat glow far better than the 12-micrometre point of 2010, and reach 22 micrometres, where the star
  was not detected. It would find or exclude panels cooler than roughly 700 K (*Guess*: the limit is how well
  the star's own light is known there, a few percent). Time on JWST is given out by the Space Telescope Science
  Institute: through its regular calls for proposals, and outside them as Director's Discretionary time for
  urgent cases, of which typically under 10 to 15 hours each (*Known*).
- **SPHEREx** keeps photographing the star. Each big flare that TESS records is a new chance of an image in
  the right hours, but one image is too coarse (5.6).
- **Stars that flare often** would make the time-resolved test practical: with several big flares a day, a
  stare of one or two days would hold many. None of the flagged stars is such a star.

### 5.8 The step and the exposures on one clock

Asked by the user: a chart with the infrared on the same time axis as the step, to the minute. It is on the
page (figure "the step and the infrared measurements, on one clock"). Its numbers:

Visible light, TIC 176980970, average over the 14 biggest flares in half-hour steps, from the saved 10-minute
record of each flare (`out_v3/tess_176980970.npz`, `long_resid`). Percent above usual, with the uncertainty of
each average (the scatter between flares divided by the root of their number):

| Half hour ending at | 1.5 h | 2 | 2.5 | 3 | 3.5 | 4 | 4.5 | 5 | 5.5 | 6 | 6.5 | 7 | 7.5 | 8 | 8.5 | 9 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Extra light | +0.16 | +0.30 | +0.23 | +0.22 | +0.16 | +0.16 | +0.14 | +0.13 | +0.09 | +0.26 | +0.10 | +0.12 | +0.18 | −0.04 | −0.02 | −0.08 |
| Uncertainty | 0.16 | 0.15 | 0.09 | 0.07 | 0.10 | 0.08 | 0.06 | 0.07 | 0.09 | 0.04 | 0.09 | 0.07 | 0.06 | 0.08 | 0.06 | 0.07 |

Before the flare (4 hours) and from 7.5 to 14 hours after it the averages lie between −0.10 and +0.08. The
extra light is level at 0.09 to 0.26% from 3 hours on and gone in the half hour that starts at 7 h 30 min.

Infrared, after the flare of 4 February 2023 (peak at MJD 59979.35886), against the middle of the 47 good
exposures of that visit: 7 h 52 min (+0.3% and −0.4%), 11 h 00 min (−6.4% and +0.5%), 14 h 07 min (−0.1% and
+1.2%), then every 3 h 07 min for almost 7 days. This one flare alone cannot show a step of 0.15%: its own
half-hour averages scatter by about 0.3%.

### 5.9 The hours before the flares

Asked by the user on 20 November: the charts of the two open stars should also show the hours before a flare.
Same recipe as the second look of test 03 (`flarestack/extra/hours_before.py`): the hour of the flare is left
out, and the hours before a flare are part of what the star's usual level is fitted to, so they should lie near
zero. Values in ppm (0.01% is 100 ppm).

TIC 176980970 (noise of one hour's average: 450 to 640 for the biggest, 410 to 580 for the middle, 340 to 480
for the smallest):

| Hours from the peak | −8 | −7 | −6 | −5 | −4 | −3 | −2 | −1 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 14 biggest | +754 | +376 | −593 | +269 | −125 | −526 | −461 | +908 | +2,998 | +2,236 | +1,303 | +1,356 | +1,596 | +1,497 | +85 | −366 | −350 | −373 | −396 |
| 17 middle | +548 | −40 | +113 | −141 | −645 | −190 | +524 | −307 | +1,751 | +734 | +258 | +408 | −74 | −131 | −245 | −91 | +579 | −393 | +605 |
| 25 smallest | −528 | −115 | +161 | +409 | +132 | +137 | +171 | +667 | +692 | +198 | +29 | −76 | +586 | −112 | +85 | +542 | +653 | +327 | +152 |

Before the flares the three groups scatter around zero by up to 0.09%, which is one to two times the noise of
an hour. The four hours of the step (+0.13 to +0.16%) stand two to three times the noise above that, each.

KIC 6219880, its 15 flares, from the search's own record (noise of one hour's average 27 to 83):

| Hours from the peak | −8 | −7 | −6 | −5 | −4 | −3 | −2 | −1 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| all 15 | +59 | −48 | −72 | −26 | +81 | −5 | +19 | left out | +265 | +228 | +173 | +233 | +10 | −1 | +49 | +23 | −34 | −31 | +20 |

In the first hour after the peak only 8 of the 15 flares can be used. The page's earlier numbers for hours 1
to 9 (+319, +228, +173, +233, +4, +21, +49, +23) came from a slightly different way of averaging; the chart now
uses the row above throughout.

The half-hour records on the page start 8 hours before the peak as well (same files as 5.8). For KIC 6219880
the steps are 29.4 minutes, Kepler's own sampling: +0.016 to +0.026% from 1.8 to 4.75 hours after the peak,
and within 0.01% of zero before the flare and from 5.2 hours on. The nearest infrared exposure to any of its
flares is 27 days away (flare of 4 April 2010, exposure of 1 May 2010).

### 5.10 What the infrared would show through a flare (a prediction, no new data)

Asked by the owner on 20 November: for the two open stars, predict and chart what the infrared would show
before, during and after a flare. Written on 23 November. It is on the page as the last chart of each star's
block, marked "Prediction, not data". The sizes are those of section 2.

| Reading | Before the flare | The flare itself | The hours of the step | After the step |
|---|---|---|---|---|
| A swarm that turns its panels | usual level (star plus heat glow) | not predicted: the flare's own infrared light comes on top | lower, by the heat glow of the panels that turned | back at the usual level |
| An ordinary afterglow | usual level | not predicted | higher, by far less than in visible light | usual level |
| Dust | usual level | not predicted | the same or higher | the same or higher |

How deep the drop would be, for a swarm equally thick in all directions (*Worked out*, from the tables of
section 2):

| Star | The step lasts | Drop at 4.6 µm | Drop at 8 to 12 µm | Drop at 12 µm for panels at 1000 K, 600 K, 300 K |
|---|---|---|---|---|
| TIC 176980970 | 7.5 hours | up to 1.2% | 2 to 17% | 3.2%, 9.1%, 17% |
| KIC 6219880 | 5 hours | up to 0.6% | 1 to 10% | 2.0%, 5.5%, 10% |

- **Why the drop equals the heat glow of section 2.** The step is the share of light the panels stop blocking.
  With equal thickness in all directions it is also the share they stop taking, and what they do not take they
  cannot give back. A thin sheet cools within seconds (section 2), so the drop follows the turn at once and
  lasts as long as the step. If the swarm is bigger than the step and only part of it turns, the drop is still
  the heat glow of the part that turned, so the sizes stand.
- **The star's own light rises at the same time**, by the height of the step (0.15% and 0.017%), at every
  wavelength if the panels block all colours alike. That is small against the drop and is left out of the
  chart.
- **An ordinary afterglow in the infrared** (*Worked out* for an assumed temperature). Extra light that is
  hotter than the star adds a smaller share at long wavelengths than in visible light. For a glowing body at
  8,000 to 15,000 K behind the step of TIC 176980970 (0.13% at 0.8 µm) that is 0.007 to 0.015% at 4.6 to 12 µm;
  for KIC 6219880 (0.02% at 0.6 µm) 0.004 to 0.010%. The temperature is an assumption (*Guess*). For any
  afterglow hotter than the star the infrared share is below the visible one.
- **Dust.** Dust takes light and gives it back as heat, so more light means more glow, never less. By how
  much depends on how much dust there is and how far out it lies; not worked out. A drop that does not come
  back would be dust blown away for good, which the README already lists among nature's look-alikes.
- **What ordinary flare stars do in the infrared in these hours we have not measured** (open point in
  section 7). "No change" for the ordinary reading is our expectation (*Guess*).
- **What a result would mean.** A drop of the predicted depth that starts with the flare and ends with the
  extra visible light is what the idea predicts, and we know of nothing ordinary that does it (*Guess*). One
  such drop would still be one event; it would have to repeat. No drop would end the reflex for that star as
  far as the assumption of equal thickness holds. A flat belt seen edge-on takes less of the star's output
  than it blocks on our line of sight. A belt that covers 3.5% of the sky, like the one in the page's first
  animation, takes about 30 times less (1 / 0.035), so for TIC 176980970 the drop at 12 µm would be 0.1 to
  0.6% (*Worked out*). *Corrected on 3 December, see 5.13: seen from the belt's plane it is 22 times less,
  and the star's own uncovered light comes off the drop.*

### 5.11 What would improve each case, and what a steady measurement can do

Asked by the owner on 20 November, with their own expectation: measurements outside a flare "would not help
at all, or would help very little, because they could only be compared against some other similar stars, which
is a weak comparison anyway. What we would actually need is infrared both before a flare, during, and after
the flare".

Our answer: largely yes. The measurement that decides is the star compared with itself, hours apart (5.10).
JWST's mid-infrared instrument held 0.005% over hours on a bright star (*Known*, Bouwman and others 2023),
against a predicted drop of 1 to 17%. Where the picture is a little wider than the owner's:

- **A steady measurement cannot confirm.** Extra infrared light is what dust gives too.
- **It can rule out part of the range.** No extra light excludes panels cool enough for their glow to stand
  out from the star's own light. For TIC 176980970 the 12 µm point of 2010 already makes panels near room
  temperature unlikely (5.4), and a JWST measurement at 5 to 21 µm would reach panels cooler than roughly
  700 K (*Guess*, 5.7). Hotter panels add about 1 to 4% from 3.4 to 22 µm and stay open. The swarm of
  KIC 6219880 would be about nine times thinner, so only panels cooler than about 600 K would show (*Guess*).
- **The comparison need not be with other stars.** A spectrum compares the star's light at long wavelengths
  with its own light at short ones. That is firmer than the comparison of 5.4 (a spread of 4.5% among 546
  stars), but it rests on how well a red dwarf's own spectrum is known there, a few percent (*Guess*). So the
  owner's point holds in a weaker form: the yardstick is a model of the star, and it is not good to better
  than a few percent either.
- **It would set the depth to look for.** The drop through a flare cannot be deeper than the steady extra
  light.

What would improve each case:

| | TIC 176980970 | KIC 6219880 |
|---|---|---|
| Infrared before, during and after a flare (decides) | At 8 to 12 µm the drop would be 2 to 17% for 7.5 hours. Out of reach: one big flare in 45 to 65 days, and JWST answers an alert in days (5.7) | At 8 to 12 µm the drop would be 1 to 10% for 5 hours. Out of reach: one flare in 90 days |
| More flares in visible light | The step should not grow with the flare (prediction 2 of the README). That takes about 50 big flares and 14 are in hand. At one in 45 to 65 days of data the missing 36 take 4.4 to 6.4 years of TESS data on this star (*Worked out*) | The score is 6.1 where the bar is 6.0, and scores from a dozen flares move when more data arrive (test 08), so more flares would lift it clear or drop it. No telescope since Kepler measures this star to 0.02% (*Guess*) |
| The colour of the extra light | Light let through by turned panels has the star's own colour; an afterglow is bluer (the README's second kill criterion). TESS has one band. Whether another telescope could measure 0.13% in two colours through a rare flare was not assessed | Kepler has one band. Cannot be checked with what exists |
| Steady infrared outside flares | Narrows only (above) | Narrows less |

### 5.12 The flare itself on the charts (23 November)

Asked by the owner: "why the charts have empty space where the flare is supposed to be? if it's vastly over
the scale, it's ok to draw a line but unfinished ... keep the height of the chart, but draw strainght up lines
that will somewhat show how tall the flare was, or perhaps have top part of the chart as log scale and mark it
clearly". The search blanks the flare, so the charts of 5.8 and 5.9 had a gap there.
`flarestack/extra/flare_hour.py` (new) repeats the recipe of `hours_before.py` and keeps the flare's own light
in the blanked bins: the plain average of the points in each bin, where the search uses the median. Outside
those bins its numbers equal the old ones (checked for TIC 176980970: the same 19 hours as in 5.9). The two
stars' files were fetched again and deleted after reading: 40 files, 81 MB, 31 s (TESS) and 18 files, 8 MB,
8 s (Kepler).

TIC 176980970, percent above usual, with the scatter between flares divided by the root of their number:

| Flares | Height at the peak (2-minute points) | The 10 minutes around the peak | The hour after the peak | Half hours 0 to 0.5 h and 0.5 to 1 h |
|---|---|---|---|---|
| 14 biggest | 5.3 to 65, median 20 | 11.7 ± 3.1 | 4.1 ± 0.9 | 6.2 ± 1.4 and 2.0 ± 0.6 |
| 17 middle | 3.0 to 16, median 7.0 | 3.9 ± 0.4 | 1.1 ± 0.1 | |
| 25 smallest | 2.2 to 7.8, median 3.8 | 2.1 ± 0.1 | 0.38 ± 0.06 | |

KIC 6219880 (14 of its 15 flares pass this recipe; bins of 29.4 minutes): height at the peak 0.10 to 0.82%,
median 0.18%. The bin before the peak +0.036 ± 0.013%, the bin that holds the peak +0.257 ± 0.054%, then
+0.180 ± 0.036, +0.115 ± 0.017 and +0.070 ± 0.010%. The hour after the peak +0.147 ± 0.025%.

For TIC 176980970 the first hour of the flare stands about 30 times above the step (4.1% against 0.13 to
0.15%) and its peak about 80 times. For KIC 6219880 it is about 7 and 13 times (0.15% and 0.26% against
0.02%).

On the page (version 57) the four charts keep their height and their scale and carry a strip on top in which
everything above the scale is drawn on a logarithmic scale, set off by a dotted line and the words "above the
dotted line the scale is squeezed". The point at the peak is drawn at 0 hours. In the hourly chart of
KIC 6219880 the hour before the peak is the average of the two bins before the peak bin (+0.018%).

### 5.13 From which directions the drop would be seen, and the star's own light in the infrared (3 December)

Asked by the owner on 3 December (`notes/questions.md`, section 8): does the paper say that the best test is
visible and infrared light together, and should it not have a chart for it. Two things came out of checking
the paper's sentences. Both are *Worked out*, geometry and the tables of section 2, no new data:
`extra/infrared_directions.py`, printout `paper/infrared_directions.txt`. The numbers use the paper's step
for TIC 176980970, 0.126%, not the 0.15% of section 2.

**Who would see the drop.** The step in visible light needs panels between us and the star: a belt at 2.2 to
24 million km passes in front of the star for 13% to 1.2% of all observers. The heat glow comes from every
panel, in front of the star or not, and a telescope does not separate swarm and star. For flat panels that
face the star and glow from both faces (the model of the paper's section 7.2), light toward an observer at
latitude b above the belt's plane, against a source of the same power that shines equally in all directions:

| Belt reaches to | b = 0 | 30° | 45° | 60° | 75° | 90° | directions with at least half the in-plane depth |
|---|---|---|---|---|---|---|---|
| 2° either side of its plane | 1.273 | 1.103 | 0.900 | 0.637 | 0.330 | 0.035 | 87% |
| 10° | 1.267 | 1.099 | 0.900 | 0.643 | 0.352 | 0.174 | 87% |
| 30° | 1.218 | 1.072 | 0.903 | 0.701 | 0.551 | 0.500 | 93% |
| all around (a shell) | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 100% |

- My expectation for a thin belt was (4/pi) cos b: 1.273, 1.103, 0.900, 0.637, 0.330, 0. The computed curve
  agrees, and the average over all directions is 1.0000 in every row, as energy demands.
- So the infrared drop would show from 7 to 72 times as many directions as the visible step. An observer
  outside the plane would see it with no step in visible light at all.
- Left out: panels hidden behind the star (a share of about a quarter of (star's radius / distance) squared),
  and panels hiding each other.

**The star's own light.** Panels that turn uncover the star, and its light rises by the height of the step at
every wavelength, the infrared included (5.10 said so and left it out of the chart as small). For a belt it
is not small. Net change while the panels are turned, minus = fainter:

| At 12 µm | Swarm all around: heat glow, net | Belt as tall as the star's face: share of the sky | heat glow toward its plane | net in the plane | seen from 30° | from 60° |
|---|---|---|---|---|---|---|
| panels at 1000 K, 2.2 million km | 2.72%, −2.59% | 13.3% | 0.460% | −0.334% | −0.399% | −0.232% |
| panels at 600 K, 6.1 million km | 7.62%, −7.50% | 4.8% | 0.466% | −0.340% | −0.403% | −0.233% |
| panels at 300 K, 24 million km | 14.56%, −14.44% | 1.2% | 0.222% | −0.097% | −0.193% | −0.111% |

- At 21 µm the same belts give −0.44%, −0.61% and −0.58% in the plane. At 7.7 µm: −0.21%, −0.11%, +0.09%.
  At 4.6 µm: −0.05%, +0.07%, +0.13%. So for a belt the sign of the change is safe only from about 12 µm on.
- For a thin belt seen from its plane the net change at 12 µm is a drop only if the belt covers more than
  3.6% (1000 K), 1.3% (600 K) or 0.7% (300 K) of the sky.
- **Correction to 5.10.** It said that a belt covering 3.5% of the sky "takes about 30 times less", so the
  drop at 12 µm would be 0.1 to 0.6%. Two faults. Thirty times less is the average over all directions; an
  observer in the belt's plane gets 1.27 times that, one part in 22. And the star's own extra light comes off:
  for that belt the net change at 12 µm is +0.005% (1000 K), −0.21% (600 K) and −0.52% (300 K). The paper's
  section 7.2 carried the same sentence and is corrected. The page said "about 30 times less" until version
  66 (3 December, on the owner's yes); it now says 22 times less, with the star's own light coming off.

**What a flare does at these wavelengths, from records** (*Known*, read on 3 December). Five flares of the star
TRAPPIST-1 were seen by the Spitzer telescope at 4.5 µm: the star brightened by 0.15 to 1.3% for 11 to 65
minutes (Ducrot and others 2020, table 10). They are modelled as a sudden rise and a fade. No paper I read
reports the light going below its level before the flare, and none says it looked at the hours after. This is
the first record we hold of the ordinary reading in the infrared; 5.10 had it as a *Guess*.

**A natural look-alike of the same sign** (*Known*, read on 3 December). Infrared dips during flares were
reported once, in 1988, for the K band. Tofflemire and others (2012) call those analyses doubtful: their own
measurements of three flare stars in visible and near-infrared light at once, 47 hours, show no change in the
infrared at four large flares, to within 0.5 to 1.1%. Such a dip would belong to the flash itself, minutes,
and not to the hours after it. The paper's section 7.2 names it.

## 6. What it rules out, and what it cannot

- It rules out nothing about the reflex. The third sign is untested for every flagged star, and with the
  records that exist it cannot be tested: 2 of 280 flares have an exposure in the right hours, and the
  exposures are several times too coarse.
- For TIC 176980970, a swarm of panels near room temperature, equally thick in all directions, is unlikely
  (3 spreads). Warmer panels are not settled.
- For KIC 6219880 the infrared says nothing.
- For the six stars that are explained or fell away, nothing changes.

## 7. Open points

- The 12 and 22 µm excess of KIC 6290811, and the smaller one of KIC 3626325: their own, or a neighbour in
  the beam?
- The K colour of TIC 176980970.
- A count over all testable stars of infrared exposures that fall after big flares. The README's guess was
  about 75. Averaged, they could show what ordinary flare stars do in the infrared in those hours. They could
  not test a single star.

## 8. How to reproduce

    cd flarestack
    .venv/bin/python -I extra/infrared.py out_v3 --mission tess --id 176980970 --ra 101.6012 --dec -70.6342
    .venv/bin/python -I extra/infrared.py out_kepler --mission kepler --id 6219880 --ra 296.02812 --dec 41.52169 --brief
    .venv/bin/python -I extra/infrared_colours.py --source 5266642318884581632 --share 0.0015 --teff 3257
    cd ../cutoff
    ../flarestack/.venv/bin/python spectra.py star --name tic176980970 --ra 101.6012 --dec -70.6342 --det 1,2,3,4,5,6 --pm 3.5,40.2 --out ../flarestack/data_ir/spherex

The printout for all eight stars is `flarestack/infrared_flagged_stars.txt`. Positions of the other stars are
from the MAST name service. Downloads go to `flarestack/data_ir/` (not in the repository).

The directions and the net change (5.13), from `flarestack/`, a few seconds, no data:

    .venv/bin/python -B extra/infrared_directions.py

The flare's own light (5.12), from `flarestack/`; each run fetches the star's files and deletes them again:

    .venv/bin/python extra/flare_hour.py out_v3 --id 176980970
    .venv/bin/python extra/flare_hour.py out_kepler --id 6219880

## 9. Corrections and changes

- **3 Dec.** 5.13 added: the drop by viewing direction, and the net change with the star's own uncovered
  light. 5.10's sentence on a belt ("about 30 times less") is corrected there. The paper's Figure 1 has a
  panel for the infrared since that evening.
- **23 Nov.** The page gave the drop at 8 to 12 micrometres for KIC 6219880 as "1 to 6%". By the table of
  section 2 it is 1.4 to 10%: the 6% left out panels near room temperature at 12 micrometres. The page now
  says 1 to 10%.
- **23 Nov.** Section 2 says the heat glow falls "by up to its full size" and "if only part of the swarm
  turns, less". More exactly: the drop is the heat glow of the panels that turned, and those are the panels
  that make the step. The sizes of section 2 hold whether the swarm is as big as the step or bigger (5.10).
- **23 Nov.** On the page, each open star's block has a new last part: the predicted infrared through a flare,
  what would decide, what would improve the case, and what infrared outside a flare can do (page version 56).
  The two cards at the top of the page and the paragraphs under them say the same.
- **19 Nov.** The page's account of idea 1 did not say that the third sign had never been tested. It does now.
- **20 Nov.** On the page, everything about each open star now sits in its own block at the top of the list of
  flagged stars: hour by hour from 8 hours before the flare, the half-hour record with the infrared on the same
  clock, the steady heat glow and what would test it (page versions 35 to 37).
- **19 Nov.** The README guessed "about 75 chance overlaps" of an infrared visit with the hours after a big
  flare, over all stars. For the eight flagged stars the count is 2 of 280 flares.
- **23 Nov, evening.** The charts of the two open stars on the page now show the flare itself (5.12, page
  version 57). The README of idea 1 has a new section on where a swarm would sit; by it, room-temperature
  panels do not fit the five-hour step of KIC 6219880, which bears on the 10% line of 5.10.

## 10. Sources

- [NASA/IPAC Infrared Science Archive](https://irsa.ipac.caltech.edu/): the AllWISE catalogue and the WISE and
  NEOWISE single exposures. [NEOWISE data releases](https://irsa.ipac.caltech.edu/data/WISE/docs/release/NEOWISE/)
  and [NASA's note on the end of the mission](https://www.jpl.nasa.gov/news/nasa-mission-concludes-after-years-of-successful-asteroid-detections/):
  the survey's dates.
- [SPHEREx data archive](https://irsa.ipac.caltech.edu/Missions/spherex.html): the images.
- [Gaia archive](https://gea.esac.esa.int/archive/): the Gaia Catalogue of Nearby Stars.
- [Mamajek's table of mean dwarf-star colours](https://www.pas.rochester.edu/~emamajek/EEM_dwarf_UBVIJHK_colors_Teff.txt)
  (version 2022.04.16, after Pecaut and Mamajek 2013): the infrared colours of stars like the Sun.
- [MAST](https://mast.stsci.edu/): star positions, and the list of telescopes that observed the two open stars.
- [Bouwman and others 2023](https://arxiv.org/abs/2211.16123): the precision of JWST's mid-infrared instrument
  in a time series.
- JWST documentation: [targets of opportunity](https://jwst-docs.stsci.edu/methods-and-roadmaps/jwst-target-of-opportunity-observations),
  [the zone it can always see](https://jwst-docs.stsci.edu/jwst-observatory-characteristics/jwst-target-viewing-constraints/jwst-continuous-viewing-zone-cvz),
  [Director's Discretionary time](https://jwst-docs.stsci.edu/jwst-opportunities-and-policies/jwst-cycle-5-director-s-discretionary-dd-time-proposals).
- [Ducrot and others 2020](https://arxiv.org/abs/2006.13826), Astronomy and Astrophysics 640, A112 (abstract,
  sections 2.1, 3.3, 4 and table 10 read word for word through the fetch tool on 3 December): five flares of
  TRAPPIST-1 at 4.5 micrometres, and the Spitzer campaigns on that star.
- [Tofflemire and others 2012](https://arxiv.org/abs/1111.1793), The Astronomical Journal 143, 12 (the first
  third read word for word through the fetch tool on 3 December): no infrared change at four large flares;
  earlier reports of infrared dips during flares.
