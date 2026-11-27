# Test 03: the three flagged stars

| | |
|---|---|
| Idea | 1, flare reflex |
| Status | done, open |
| Dates | 13 November 2026 |
| Data | TESS 2-minute light curves of three stars, 68 files, 135 MB, fetched again from MAST and deleted |
| Cost | under a minute per run; nothing kept; no money |
| Tool | `flarestack/vet.py`, `flarestack/extra/skipped_flares.py`, `flarestack/extra/danger_level.py` |
| Result in one line | The extra light follows only the biggest flares. That fits an afterglow and it fits a reflex with a danger level, so the stars are not settled. Several things make a swarm the less likely reading. |

## 1. Question

[Test 02](test-02-tess-3169-stars.md) left two stars that passed every automatic check and a third at the
chance level. Are they steps of the kind a swarm would make, or ordinary afterglows that slipped through?

## 2. What each reading predicts

| Check | Reflex that follows every flare | Reflex with a danger level | Ordinary afterglow |
|---|---|---|---|
| Step after the smaller flares | same step | nothing | little or nothing |
| Extra light against flare size | flat | off, then on at one size, then flat | keeps growing |
| End of the extra light | the same time after every flare | the same time after every flare | later after bigger flares; tied to the star if a patch on it glows |
| Colour of the extra light | the star's own colour | the star's own colour | bluer than the star |

The page's own chapter 1 describes the middle column: "below some danger level nothing happens, and above it
the panels turn and the step always has the same height". So a missing step after the smaller flares cannot
tell a reflex from an afterglow. Only the second and fourth rows can, and the second needs many big flares.

## 3. Data

The three stars. Catalogue values are *Known*, from the TESS Input Catalog (Stassun and others 2019). Rotation
periods and flare counts are *Worked out* by the tool.

| | TIC 176980970 | TIC 270491761 | TIC 159510452 |
|---|---|---|---|
| Position (RA, Dec, degrees) | 101.6012, −70.6342 | 232.2623, +67.7120 | 247.6026, +81.5359 |
| TESS magnitude | 13.28 | 12.52 | 12.91 |
| Temperature | 3,257 K | 3,365 K | 3,387 K |
| Radius, mass (Sun = 1) | 0.422, 0.416 | 0.432, 0.427 | 0.416, 0.410 |
| Output (Sun = 1) | 0.0180 | 0.0216 | 0.0205 |
| Distance | 81.6 pc (266 light-years) | 63.1 pc (206 light-years) | 72.4 pc (236 light-years) |
| Rotation | 14.74 h | 47.16 h | 43.45 h |
| TESS sectors with 2-minute data | 40 | 17 | 11 |
| Days of data | 903 | 367 | 259 |
| Flares found | 79 | 62 | 56 |
| Big flares (search class) | biggest 25%: 20, of which 14 usable | biggest 50%: 31, of which 12 usable | biggest 50%: 28, of which 15 usable |
| Neighbours within 63 arcsec (3 TESS pixels) | faint ones only, brightest T = 15.0 | T = 13.5 and 14.9 at 49 arcsec | T = 14.1 and 13.1 at 53 arcsec |
| Light from neighbours in the aperture (catalogue) | 1.1% | 4.3% | 0.4% |

All three are faint red dwarfs, less than half as wide as the Sun. All three spin fast, like most of the
sample (median rotation 1.56 days), so "seen only around fast-spinning stars" cannot be tested here.

## 4. Method

1. **What the search flagged.** Read from `out_v2/stage2.csv` and `afterglow.py --show`.
2. **Second look, `vet.py`.** The star is downloaded again. All its flares are put in three groups by energy:
   the search class, and the rest in two halves. For every usable flare the measure is the brightness inside
   the flagged step (from when the flares have ended until the step's end) minus the brightness in the 3 hours
   after (1 hour in the short window set, where the window ends at 4 hours). Noise comes from the same recipe
   at 4,000 random moments. A fake step of the flagged size is then added after every flare and everything is
   measured again; the change in the smaller flares' number is what a real step would put there.
3. **By flare size.** All usable flares in 4 or 5 equal groups by energy, and two fits: growing with flare size
   (a power law) and switched on above one size.
4. **By peak height and skipped flares, `extra/skipped_flares.py`.** The same measure taken straight from the
   detrended brightness, with all flares sorted by height, and separately for big flares that the search
   skipped because another big flare or a data gap fell inside its long baseline window.
5. **Hazards, `extra/danger_level.py`.** Rough physics of what each flare would do to a panel, section 5.8.
6. **By eye.** Raw brightness around every used flare (picture not kept; ordinary-looking flares in all three).

## 5. Results

### 5.1 What the search flagged

Scores are in units of the spread of chance-only fits. Chance alone reached 5.79 in 4,131 tries, which put the
threshold at 6.29.

| | TIC 176980970 | TIC 270491761 | TIC 159510452 |
|---|---|---|---|
| Window set | long (0 to 12 h) | short (0 to 4 h) | short |
| Score | 7.92 | 6.59 | 5.80, below the threshold |
| Step | 0.126% until 7.5 h after the peak | 0.201% until 3.0 h | 0.136% until 3.0 h |
| Level (early excess over late excess) | 0.69 | 0.98 | 1.33 |
| Smaller half and bigger half of its big flares | 0.123% and 0.152% | 0.164% and 0.202% | 0.197% and 0.106% |
| Earlier half and later half | 0.096% and 0.169% | 0.159% and 0.164% | 0.197% and 0.101% |
| Score in the other window set | −0.92 | 6.20, with the same step and end | 3.34 |

Pictures: [176980970](../../flarestack/out_v2/tess_176980970_stage2.png),
[270491761](../../flarestack/out_v2/tess_270491761_stage2.png),
[159510452](../../flarestack/out_v2/tess_159510452_stage2.png).

In TIC 159510452 the "end at 3 h" rests on a single low point in the average; the light is back up half an
hour later. Leaving out any one flare kept the scores of TIC 270491761 and TIC 176980970 above 5.6 (measured
before the random numbers were fixed; the scores themselves move by a few tenths with the random numbers).

### 5.2 Second look: the smaller flares

Brightness inside the flagged step minus the hours after it, in ppm (10,000 ppm = 1%).

| | TIC 176980970 | TIC 270491761 | TIC 159510452 |
|---|---|---|---|
| Biggest flares (search class) | +2,014 ± 416 (14 flares) | +2,488 ± 478 (12) | +1,892 ± 610 (14) |
| Middle | +561 ± 378 (17) | +316 ± 741 (5) | −90 ± 806 (8) |
| Smallest | −501 ± 312 (25) | +156 ± 586 (8) | −301 ± 760 (9) |
| All smaller flares together | −72 ± 240 (42) | +218 ± 460 (13) | −202 ± 553 (17) |
| A real step of the flagged size would show in them as | +1,118 | +1,904 | +1,310 |
| They fall short of that by | 4.9 sigma | 3.7 sigma | 2.7 sigma |
| An afterglow in proportion to flare energy would give | +296 | +900 | +328 |
| They differ from that by | 1.5 sigma | 1.4 sigma | 0.9 sigma |

Pictures: [176980970](../../flarestack/out_v2/tess_176980970_vet.png),
[270491761](../../flarestack/out_v2/tess_270491761_vet.png),
[159510452](../../flarestack/out_v2/tess_159510452_vet.png).

The smaller flares are real flares. The weakest peaks stand 3.5, 4.2 and 3.8 times above the noise of a
single 2-minute point and the typical ones 8.6, 6.3 and 5.4 times, each flare over at least three points in a row. Keeping only the
clearest ones (peak at least 6 times the noise) changes nothing: −35 ± 300 ppm (27 flares), +90 ± 629 (7),
+224 ± 1,023 (5).

So: **the step does not follow every flare.** By section 2 that settles nothing between a reflex with a
danger level and an afterglow.

### 5.3 Hour by hour, TIC 176980970

Average extra brightness in each hour after the peak, ppm. Noise of each average: about 570, 520 and 430 ppm.

| Hours after the peak | 1–2 | 2–3 | 3–4 | 4–5 | 5–6 | 6–7 | 7–8 | 8–9 | 9–10 | 10–11 | 11–12 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 14 biggest flares | +2,998 | +2,236 | +1,303 | +1,356 | +1,596 | +1,497 | +85 | −366 | −350 | −373 | −396 |
| 17 middle flares | +1,751 | +734 | +258 | +408 | −74 | −131 | −245 | −91 | +579 | −393 | +605 |
| 25 smallest flares | +692 | +198 | +29 | −76 | +586 | −112 | +85 | +542 | +653 | +327 | +152 |

After the biggest flares the light is roughly level from hour 3 to hour 7 and gone by hour 8. That shape is
what got the star flagged.

### 5.4 By flare size

All usable flares in equal groups by energy (equivalent duration, the flare's light counted in seconds of the
star's normal light in the TESS band). Same measure as 5.2, ppm.

| TIC 176980970 | | TIC 270491761 | | TIC 159510452 | |
|---|---|---|---|---|---|
| 8–19 s | −856 ± 450 | 8–17 s | +67 ± 626 | 7–17 s | −146 ± 806 |
| 20–25 s | −144 ± 470 | 18–27 s | +393 ± 677 | 17–21 s | −171 ± 806 |
| 25–47 s | +579 ± 470 | 30–40 s | +2,125 ± 677 | 27–50 s | +1,404 ± 806 |
| 47–81 s | +573 ± 470 | 43–101 s | +2,850 ± 677 | 60–579 s | +2,053 ± 862 |
| 91–741 s | +2,218 ± 470 | | | | |

| Fit over all usable flares (chi-square, lower is better) | TIC 176980970 (56 flares) | TIC 270491761 (25) | TIC 159510452 (31) |
|---|---|---|---|
| Growing with flare size (best power) | 92.9 (0.75) | 13.7 (0.80) | 20.0 (0.50) |
| Switched on above one size | 88.1 (114 s) | 8.8 (30 s) | 16.0 (40 s) |

The switch fits a little better in all three. That is not a result. The switch has the freedom to sit
anywhere, which is worth a few units by itself, and the big flares are the ones the stars were picked for, so
luck pushes their average up and makes a jump at our own dividing line. In TIC 270491761 the best switch sits
exactly on that line (30 s). The noise is also not well known: chi-square per flare is 1.6 for the first star
and 0.4 for the second.

Sorted by peak height instead of energy (`extra/skipped_flares.py`), the picture changes:

| TIC 176980970 | | TIC 270491761 | | TIC 159510452 | |
|---|---|---|---|---|---|
| 2.2–3.4% | −724 ± 433 | 1.8–2.5% | +449 ± 550 | 1.9–3.0% | −221 ± 696 |
| 3.5–6.1% | +912 ± 433 | 2.6–3.3% | +594 ± 550 | 3.2–4.4% | +628 ± 738 |
| 6.1–7.5% | +142 ± 433 | 3.8–6.4% | +1,760 ± 550 | 5.0–8.9% | +870 ± 738 |
| 7.6–12.2% | +256 ± 433 | 6.5–10.6% | +2,050 ± 594 | 9.2–103% | +3,844 ± 738 |
| 16–65% | +1,948 ± 451 | | | | |

In the second and third star this looks like a steady climb. **With 12 to 15 big flares per star the data
cannot choose between a switch and steady growth.**

### 5.5 Big flares the search never used

Big flares skipped by the search played no part in picking the stars. Few are usable: 3, 1 and 1.

| | Averaged by the search | Skipped by the search |
|---|---|---|
| TIC 176980970 | +1,843 ± 417 (14) | +2,838 ± 902 (3) |
| TIC 270491761 | +2,246 ± 420 (12) | +2,193 ± 1,455 (1) |
| TIC 159510452 | +2,682 ± 539 (15) | +3,120 ± 2,087 (1) |

All five agree with the flagged values. That hints that the extra light after big flares is real and not only
luck. It says nothing about reflex or afterglow.

### 5.6 How unusual is the extra light in size?

It is not. Against the 2,161 stars with curves, the afterglow of these three is stronger than 63% to 76% of
stars in the hours where they were flagged. About one star in three or four has an afterglow at least as
strong. Only the shape was flagged.

| Hours after the peak | Sample median | TIC 176980970 | TIC 270491761 | TIC 159510452 |
|---|---|---|---|---|
| 0.5–2 | +1,730 ppm | +2,276 (above 63% of stars) | +2,673 (71%) | +2,887 (74%) |
| 2–4 | +848 | +1,512 (71%) | +1,166 (62%) | +1,721 (74%) |
| 3–8 | +490 | +1,167 (76%) | −194 | −93 |

### 5.7 The half-turn match in TIC 176980970

The extra light ends 7.5 hours after the flare. The star turns once in 14.74 hours, so that is half a turn
(7.37 h).

*Worked out:*

- A swarm in its own orbit keeps its own time. A flat panel at 27 °C sits 0.163 AU from this star, where
  one orbit takes 37 days.
- An orbit that takes exactly one turn of the star lies at 0.0106 AU, 5.4 star-radii from the centre. A flat
  panel there would be at about 900 °C.
- The search tried 17 end times (2.5 to 10.5 h in half-hour steps). Landing on a quarter or half turn by luck
  is about 2 in 17, roughly 1 in 10.
- A swarm does not need the spin to explain 7.5 hours: a gas cloud at 900 km/s takes 7.5 hours to reach
  0.163 AU.

*Guess:* a bright patch on the star follows the spin without any coincidence, because it rotates out of sight.
So does gas held in the star's magnetic field, one of the look-alikes in chapter 1.

Two swarm versions would also keep time with the spin: a swarm in the hot one-turn orbit, or a rule "stay
turned while the patch that flared is facing you". Each is an extra assumption added to fit one number. A
disc, a tilt or a moving orbit alone does not do it.

**The match is a hint toward the star, not proof.**

### 5.8 Would small flares be harmless and big ones dangerous?

Asked by the user: does a danger level between these stars' small and big flares make physical sense, for
hardware like ours or up to 1,000 times tougher? All *Worked out* and rough; `extra/danger_level.py` lists
every input. Panels are placed where a flat panel sits at 27 °C (0.16 to 0.18 AU). The dose of a storm and
the light collected both fall with the square of distance, so the comparisons below hold at other distances
too.

Scale first. The worst solar flare with a measured total, 28 October 2003, gave more than 4.6 × 10³² erg
(*Known*, a preliminary figure). The **smallest** flare we can see on these stars is already 1.5 to 1.8
times that, a typical small one 3.6 to 5.1 times, a typical big one 11 to 22 times, the biggest 80 to 290 times.

| Hazard | Smaller flares (typical) | Big flares (typical, and biggest) | Does turning edge-on help? | Danger level possible? |
|---|---|---|---|---|
| Heat of the flash on a 27 °C panel | +3 to +5 °C | +6 to +17 °C, biggest +48 to +68 °C | yes | No. Harmless for both. |
| Ultraviolet in the flash | all flares of a year give 1/1,100 to 1/2,700 of what an Earth satellite gets from the Sun in a year | same total | yes | No. Harmless for both. |
| Fast protons, in units of the worst solar storm as felt at Earth | 120 to 190 each | 340 to 810 each, biggest 2,600 to 9,600 | no, they come from all sides and pass through a thin sheet | No. Dangerous for both, and turning does not help. |
| Push of the gas cloud, compared with the push of the starlight, if clouds follow the Sun's rule | 14 to 22 times | 40 to 96 times, biggest 300 to 1,100 | yes, the cloud flows straight out | No. Every flare we see is a gale. |
| The same, if clouds carry 100 times less energy (as found for other stars) | 0.14 to 0.22 times | 0.4 to 1.0 times, biggest 3 to 11 | yes | Yes, at about 120 s of equivalent duration. |

What this says:

1. **Heat and ultraviolet cannot be the reason to flinch.** Neither small nor big flares do harm that way.
2. **Fast protons are a survival problem, not a reason to flinch.** In a year these stars deliver 17,000 to
   42,000 worst-solar-storm doses at that distance, 11% to 31% of it from the smaller flares. Hardware 1,000
   times tougher than ours would still take 17 to 42 a year. For scale, all the Sun's proton storms of 17
   years cost the SOHO spacecraft about 9% of its solar-panel output (*Known*: 23% lost in total, 40% of that
   from proton storms). Turning edge-on does not avoid them. Small flares are not harmless on this count.
3. **Only the push of the gas cloud can give a danger level**, and only for very thin, sail-like panels. A
   panel of 1 kg per square metre is moved by about 1 m/s by a typical big flare's cloud under the Sun's rule,
   against an orbital speed near 47 km/s. A sail of 1 g per square metre gets 1 km/s.
4. **Where that level falls is uncertain by a factor of about 100.** Under the Sun's rule the cloud of every
   flare we can detect pushes harder than the starlight, so small flares would be dangerous too and the missing
   step after them would count against a reflex. If these stars' clouds are 100 times weaker, the cloud pushes
   as hard as the starlight from about 120 s of equivalent duration.
5. **That level suits one star and not the other two.** In TIC 176980970 the extra light switches on between
   71 and 114 s, and 9 of its 20 big flares lie above 120 s. In TIC 270491761 and TIC 159510452 the big flares
   start at 27 to 29 s and only 5 flares in each star exceed 120 s. Most of the flares that carry their step
   would be below the danger level.

**So the "small flares are harmless" assumption holds only in a narrow case:** thin sails, weak gas clouds,
and then only for TIC 176980970. For the other two stars it is strained. Making the hardware up to 1,000
times tougher does not rescue it: toughness matters for the fast protons, and turning cannot avoid those.

### 5.9 More data that exist

TESS full-frame light curves at MAST (QLP and TESS-SPOC) cover sectors that had no 2-minute data, so the search
never used them:

| | Sectors | Cadence | Big flares expected (*Guess*, from the rate so far) |
|---|---|---|---|
| TIC 176980970 | 32, 33 | 10 minutes | about 1 |
| TIC 270491761 | 74, 75, 76, 77, 80, 81 | 200 seconds | about 4 |
| TIC 159510452 | 14, 25, 26 and 73, 74, 75, 79, 86 | 30 minutes and 200 seconds | about 7, counting only the 200-second sectors |

They can show whether the extra light repeats in data that played no part in picking the stars. They cannot
tell reflex from afterglow. The tool does not read this format yet; about an hour of work, a few MB of download.

Started on 14 November as [test 06](test-06-fresh-sectors.md).

### 5.10 Are the three stars neighbours?

Asked by the user: two of them being 63 light-years apart sounds close. *Worked out* from the catalogue
positions and distances, and counted in the Gaia Catalogue of Nearby Stars (331,312 objects within about 100
parsecs):

| | TIC 176980970 | TIC 270491761 | TIC 159510452 |
|---|---|---|---|
| Distance to TIC 270491761 | 467 light-years | | 63 light-years |
| Distance to TIC 159510452 | 499 light-years | 63 light-years | |
| Catalogue stars within 63 light-years of it | 2,180 (a slight undercount, its ball reaches past the edge of the catalogue) | 2,147 | 2,232 |
| Angle from the nearer pole of TESS's sky | 5.9 degrees | 14.5 degrees | 15.9 degrees |
| Motion across the sky, thousandths of an arcsecond a year | +3.5, +40.2 | −21.6, +53.9 | +25.6, −4.9 |

For comparison the same catalogue has 2,313 stars within 63 light-years of the Sun; 707 stars lie within 63
light-years of both northern stars at once; and a star's nearest neighbour is typically about 4 light-years
away. So each of the two northern stars has about two thousand stars nearer to it than the other one. They are
not neighbours and do not travel together.

Why two of them share a patch of sky and the third sits opposite: all three are within 16 degrees of the two
poles of TESS's sky, where TESS watches stars for up to a year at a time. Stars there have the most recorded
flares, so they are the most likely to pass the checks. About four in ten of the testable stars have 10 or
more sectors of data, which puts them in those zones.

## 6. What it rules out, and what it cannot

Ruled out: a step that follows every flare, in all three stars (2.7 to 4.9 sigma).

Not ruled out: a reflex with a danger level. Not shown either.

## 7. Open points

For and against a swarm, star by star.

**TIC 176980970**
- For: the light is level for hours and drops within about an hour; it shows in the earlier and the later
  years; the highest score of the three; three skipped big flares show it too.
- Against: it ends at half a turn of the star (a hint, section 5.7; weakened on 24 November by
  [test 11](test-11-half-turn-check.md): a patch that turns out of sight would last a different time after
  each flare, and the data do not show that); sorted by size the light climbs gradually; ordinary in size.

**TIC 270491761**
- For: the average drops from +0.25% to zero between hour 3 and hour 4, in both halves of its flares.
- Against: its 12 big flares are all nearly the same size (the bigger half is 1.8 times the smaller), so the
  "same after smaller and bigger flares" check could not fail; the jump by energy sits on our own dividing
  line and becomes a climb when sorted by height; score only just above the best chance score; a danger
  level at this star's flare sizes is hard to justify (section 5.8).

**TIC 159510452**
- For: it passes the shape checks.
- Against: score at the chance level; the end rests on one low point; the other window set scores 3.3.
  Most likely chance.

**Against all three:** they are the extremes of 1,723 stars; the extra light is ordinary in size; a dozen noisy
flares each.

**Standing:** the first two are open questions and not evidence of a swarm. *Guess:* strong ordinary afterglows.

**What would settle it:** about 50 big flares per star (same height or growing), or the colour of the extra
light (an afterglow is bluer than the star, unblocked starlight is not). The extra sectors in 5.9 are a
smaller step.

## 8. How to reproduce

    cd flarestack
    .venv/bin/python afterglow.py out_v2 --show 176980970        # what the search flagged, with a picture
    .venv/bin/python vet.py out_v2 --id 176980970                # sections 5.2, 5.3, 5.4 (by energy), 5.6
    .venv/bin/python extra/skipped_flares.py out_v2 --id 176980970   # sections 5.4 (by height) and 5.5
    .venv/bin/python extra/danger_level.py out_v2 --id 176980970     # section 5.8

The same for 270491761 and 159510452. Each run downloads the star again (21 to 81 MB) and deletes it.

## 9. Corrections and changes

- **13 Nov, first report.** I told the user three stars had passed every check. After the search was rerun
  with fixed random numbers the highest chance-only score rose from 4.75 to 5.79 and the threshold from 5.25
  to 6.29. Two stars pass; TIC 159510452 sits at the chance level.
- **13 Nov, second look.** I first reported the three as ordinary afterglows because their smaller flares show
  no step. The user objected: small flares were never expected to trigger a reflex. Correct, and the page says
  so in chapter 1. The page, `vet.py` and these notes now say "not settled".
- **13 Nov, how the shortfall is measured.** First against the big flares' own number (3.4, 2.5, 4.3 sigma),
  which includes their natural afterglow. Now against what a fake step of the flagged size adds (4.9, 3.7,
  2.7 sigma).
- **13 Nov, the spin.** I wrote that a swarm has no reason to keep time with the star's spin. Too strong; see
  5.7. The page now calls the match a coincidence of about 1 in 10 for a swarm in its own orbit.

## 10. Sources

- [Stassun and others 2019](https://arxiv.org/abs/1905.10694): the TESS Input Catalog; sizes, temperatures,
  outputs and distances of the three stars (read through the VizieR copy, catalogue IV/39).
- [Takahashi, Mizuno and Shibata 2016](https://arxiv.org/abs/1611.06015): how the gas cloud and the proton
  flux of an eruption grow with flare energy (cloud mass as the 2/3 power, proton flux as the 5/6 power in
  theory, about the 1.2 power in solar data).
- [Moschou and others 2019](https://arxiv.org/abs/1904.09598): gas clouds of other stars carry roughly two
  orders of magnitude less energy of motion than the Sun's rule predicts.
- [Curdt and Fleck 2015](https://arxiv.org/abs/1505.07952): SOHO's solar panels fell to about 77% of their
  output; about 40% of that loss came from solar proton storms.
- [LASP poster, AAS meeting 204, 2004](https://aasarchives.blob.core.windows.net/archives/BAAS/v36n2/aas204/233.htm):
  the 28 October 2003 flare gave more than 4.6 × 10²⁵ J in total light. Preliminary.
- [Lang and others 2021](https://research-hub.nrel.gov/en/publications/proton-radiation-tolerant-all-perovskite-multijunction-solar-cell/):
  a newer kind of solar cell that loses under 6% at a proton dose where standard space cells already degrade.
  Read as a search summary only; it shows that tougher cells exist, not how much tougher.
- [Gaia Catalogue of Nearby Stars](https://cdsarc.cds.unistra.fr/viz-bin/cat/J/A+A/649/A6) (Gaia Collaboration 2021):
  the count of stars within 63 light-years of the Sun and of the flagged stars (read through VizieR).
- Not re-checked in this project, quoted from memory: the TESS zero point (4.03 × 10⁻⁶ erg/s/cm² for magnitude
  0, Sullivan and others 2015) and the Sun's ultraviolet share (about 115 W/m² bluer than 400 nm at Earth).
  A plain glowing-body estimate of the star's light in the TESS band gives 27% where the zero point gives 22%
  to 23%, so the flare energies move by at most a fifth.
