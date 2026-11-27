# Test 11: is the end of the extra light tied to the star's turn?

| | |
|---|---|
| Idea | 1, flare reflex |
| Status | done, open (the main point against TIC 176980970 is weaker than we said; nothing is shown either way) |
| Date | 24 November 2026 |
| Data | TIC 176980970: its 40 TESS files with 2-minute points (81 MB, fetched again and deleted after reading), the same 79 flares and 14 biggest flares as in tests 03 and 10 |
| Cost | expected: half a minute of machine time and 8 to 12 points of an AI session. Real: two runs of 35 s, 162 MB fetched in all, nothing kept; no money |
| Tool | `flarestack/extra/half_turn.py` (new) |
| Result in one line | The star's turn of 14.7 hours is certain. But a bright patch that turns out of sight should last a different time after each flare, and it does not: the average fits one length for every flare better than lengths spread by the turn, and the flares for which a patch on the spotted side would be gone within 5 hours still show the full extra light at 5 to 7.5 hours (2.9 sigma). Whether the light comes back one turn later cannot be told: +0.05% ± 0.03% where a full return would be +0.14%. |

## 1. Question

Asked by the owner on 24 November. The main point against a swarm at TIC 176980970 was that the extra light
ends at half a turn of the star, "which a bright patch rotating out of sight would do with no coincidence"
(test 03, section 5.7). The owner: are we sure of the star's turn, "can you even detect it?"; if a patch
stays bright and turns out of sight, "in another 7, 8 hours, it should be visible again"; and "the flare may
go out on different occasions, like being turned away or to the side", so "the time of the step would differ:
sometimes it would be 7 hours, sometimes it would be 4 hours, sometimes it would be 3 hours".

## 2. What each reading predicts

| Check | A patch on the star, or a cloud held above it, that turns out of sight | A swarm that turns its panels back after a set time | An ordinary afterglow that fades |
|---|---|---|---|
| Length of the extra light after each flare | different: it depends on where in the turn the flare fell | the same | longer after bigger flares |
| Average over many flares | slopes down to nothing at half a turn | level, then gone | fades |
| Light when the patch is back in view, one turn after the flare | comes back, weaker if the patch fades | nothing | nothing |

A patch gives one length for every flare only if every flare happens at the same point of the turn as seen
from Earth.

## 3. Data

The record of test 03: 903 days of 2-minute points in 79 unbroken stretches, 79 flares found by the tool, the
14 biggest of them used by the search (equivalent duration 71 to 741 s).

## 4. Method

`half_turn.py` uses the search's own flares, groups, record and baseline (as `hours_before.py`).

- **The turn.** In each stretch, with the flares cut out: the best period (Lomb–Scargle), how strong its peak
  is, the swing between the 5th and 95th percentile, the power at twice and at half that period, and the
  difference between odd and even turns folded on the period.
- **Where in the turn a flare falls.** A fit of the turn and its first overtone to the flare-free points
  within one and a half turns of the flare. 0 is the faintest point of the swing, when the most spotted side
  faces us; −0.25 is that side coming into view, +0.25 going out of view.
- **Each flare on its own.** Its extra light at 1 to 3, 3 to 5.25, 5.25 to 7.5 and 7.5 to 10 hours. The noise
  of one flare is the scatter of the same recipe at 4,000 random moments.
- **The average against shapes.** The 14 flares averaged in half-hour steps from 3 to 12 hours (18 points),
  fitted with a step, with lengths spread evenly up to a limit (what patches at random places give), and with
  a fade. Each shape was also given a second free number, its own length.
- **The longer record.** From 8 hours before to 30 hours after each flare, with a straight baseline through
  the hours before the flare and 24 to 29.5 hours after it, so that the hours in question do not shape their
  own baseline. A second version runs the baseline through 9 to 14.2 hours and 24 to 29.5 hours. Noise from
  the same recipe at 20,000 random moments. 13 of the 14 flares have the data.

## 5. Results

### 5.1 The turn is certain

| | |
|---|---|
| Period, stretch by stretch (79 stretches) | median 0.6117 days = 14.68 h; scatter 0.0021 days (0.3%); from 0.6062 to 0.6157 |
| Period over the whole record (the search's value) | 0.6141 days = 14.74 h |
| Period in the flare catalogue of Lin and others 2024 | 0.611 days |
| Strength of the peak (0 to 1) | median 0.83, lowest 0.50 |
| Swing of the star's light | median 3.2% (2.6 to 4.0%); one 2-minute point is good to 0.7% |
| Power at twice the period, at half the period | 0.001, 0.013 |
| Odd turns against even turns | they differ by 0.15% of the star's light, against a swing of 3.2% |

The swing is there in every stretch over three years, at the same period to 0.3%. Odd and even turns look
alike and there is no power at twice the period, so the true period is not twice as long (two unlike spotted
sides would show). Half a turn is 7.34 to 7.37 hours. The extra light is gone between 7 and 8 hours.

### 5.2 Where in the turn the flares fall

| | Clustering (0 = spread evenly, 1 = one point) | Chance of that much by luck |
|---|---|---|
| All 79 flares | 0.20 | 0.05 |
| The 14 biggest | 0.36 | 0.17 |

11 of the 14 biggest fell while the spotted side faced us (between −0.25 and +0.25; by luck 7, chance of 11
or more 0.03). Inside that half they are spread from −0.23 to +0.18, which is six hours of the turn. So the
big flares do come from the spotted side, more or less, and they do not come at one point of the turn.

### 5.3 Each big flare on its own

Extra light in ppm (10,000 ppm = 1%). The noise of one flare in one window is about 1,600 ppm, as large as
the step itself, so no single flare can be timed. "In view for" is how long a patch on the spotted side would
stay in view after the flare.

| Day (BTJD) | Size, s | Where in the turn | In view for | 1–3 h | 3–5.25 h | 5.25–7.5 h | 7.5–10 h |
|---|---|---|---|---|---|---|---|
| 1551.51 | 91 | −0.46 | hidden | −818 | +670 | +1,845 | +480 |
| 3697.92 | 114 | −0.46 | hidden | +5,164 | +1,135 | −327 | −1,765 |
| 1445.23 | 71 | −0.23 | 7.0 h | +2,235 | +1,883 | +1,095 | +175 |
| 2133.07 | 143 | −0.17 | 6.2 h | +6,911 | +2,896 | +883 | −739 |
| 1588.38 | 81 | −0.16 | 6.1 h | +2,222 | +1,801 | +954 | +1,894 |
| 2297.58 | 370 | −0.08 | 4.9 h | +7,272 | +6,690 | +3,591 | −1,425 |
| 1665.50 | 741 | −0.05 | 4.4 h | +7,457 | +146 | +511 | −233 |
| 3740.93 | 273 | −0.03 | 4.2 h | −1,478 | −872 | +3,428 | 0 |
| 1672.85 | 199 | −0.03 | 4.1 h | −34 | −1,353 | +1,009 | −634 |
| 2979.86 | 113 | +0.02 | 3.3 h | −1,055 | +2,064 | +1,224 | +921 |
| 3046.55 | 350 | +0.14 | 1.7 h | +2,106 | +1,120 | +2,588 | −1,873 |
| 2120.43 | 114 | +0.14 | 1.6 h | −103 | −363 | −716 | −2,115 |
| 3737.41 | 114 | +0.18 | 1.1 h | +1,878 | +652 | +1,649 | −66 |
| 3022.32 | 81 | +0.44 | hidden | +2,869 | +1,266 | +2,784 | −465 |
| **Mean** | | | | +2,473 ± 837 | +1,267 ± 521 | +1,466 ± 343 | −418 ± 302 |

Scatter between the flares against the noise of one flare: 1.86, 1.19, 0.80 and 0.71. In the second half of
the step the flares differ no more than noise alone makes them differ.

Grouped by how long a patch on the spotted side would stay in view:

| Group | Flares | 3–5.25 h | 5.25–7.5 h | 7.5–10 h |
|---|---|---|---|---|
| Gone before 3.5 h | 4 | +868 ± 822 | +1,186 ± 799 | −783 ± 792 |
| Gone between 3.5 and 5.25 h | 4 | +1,153 ± 822 | +2,135 ± 799 | −573 ± 792 |
| In view past 5.25 h | 3 | +2,193 ± 950 | +977 ± 923 | +443 ± 915 |
| Spotted side hidden at the flare | 3 | +1,024 ± 950 | +1,434 ± 923 | −583 ± 915 |
| **All 8 for which it would be gone before 5.25 h** | 8 | | **+1,660 ± 565** | |

Those 8 flares should show nothing at 5.25 to 7.5 hours if the extra light were a patch on the spotted side.
They show the whole step, 2.9 sigma above nothing. Longer in view does not go with more light late in the
step (rank correlation −0.23 over the 11 flares that have a value).

### 5.4 The average against shapes

Chi-square over 18 half-hour points from 3 to 12 hours; lower is better. The error bars are generous (the
best fit has 5.1 for 16 free points), so the gaps between the rows are, if anything, understated.

| Shape | Free numbers | Chi-square | |
|---|---|---|---|
| A step that ends at the same time after every flare | height, end | 5.1 | ends at 7.5 h, height 0.137% |
| Lengths spread evenly up to half a turn (patches at random places) | height | 13.7 | |
| Lengths spread evenly up to any limit | height, limit | 10.3 | limit 9.0 h |
| A patch on the spotted side, at the measured places | height | 16.3 | |
| A fade, any half-life | height, half-life | 15.1 | half-life 2.0 h |
| Nothing | none | 36.8 | |

The step fits best. The end of the step was chosen by the search on these same flares, which is why every
other shape was given a free length of its own as well.

### 5.5 Does the light come back one turn later?

| Hours after the flare | A patch would be | Extra light, baseline from before the flare and 24 to 29.5 h |
|---|---|---|
| 3 to 7.5 | in view (the step) | +1,586 ± 385 ppm |
| 7.5 to 14.7 | behind the star | −91 ± 362 |
| 14.7 to 22.1 | back in view | +419 ± 350 |
| 22.1 to 24 | behind the star again | +212 ± 475 |

With the nearer baseline (through 9 to 14.2 h and 24 to 29.5 h): **+482 ± 315 ppm** at 14.7 to 22.1 hours.
Hour by hour from 14 hours on: +136, +64, +289, +864, +527, +1,147, +559, +185, +76, +386, each good to about
585. Flare by flare: 9 of 13 are above nothing, and three of them (+2,313, +1,984, +1,710) carry most of the
average.

A return at the full height of the step (+1,368) is 2.8 sigma away. No return at all is 1.5 sigma away. The
four hours from 17 to 21 stand at +774 ± 292, but that stretch was picked after looking and counts for
little. No bigger flare follows any of the 13 flares within 30 hours.

## 6. What it rules out, and what it cannot

- **Not in doubt:** the star turns once in 14.7 hours.
- **Speaks against a patch that turns out of sight** (the reading behind the "main point against"): the big
  flares fall over six hours of the turn, so such a patch would last anything from 1 to 7 hours; the average
  does not slope; and the flares for which a patch on the spotted side would be gone early still show the
  light late (2.9 sigma). None of the three is decisive with 14 flares. Together they make the half-turn
  match look like the coincidence of about 1 in 10 that test 03 worked out, and not like a cause.
- **Still possible:** a patch or cloud whose place has nothing to do with the spotted side and happens to
  come into view at each flare. Nothing here can test that, because we cannot see where a flare sits.
- **Not settled:** whether some light comes back one turn later. A third of the step coming back is neither
  shown nor excluded. A swarm predicts none.
- **Nothing here makes the step itself more certain.** Luck in the top star of 2,000 and a late second hump
  of the flare stay in play, and so does the afterglow reading of test 03.

## 7. Open points

- The same check for KIC 6219880 (one turn in 6.6 days, step of 5 hours: no match with the turn to explain).
- How often an ordinary fading afterglow passes for a step by luck was never measured (journal, 24 November).
- With more big flares the return one turn later could be settled: at +0.05% it needs about four times as
  many flares as we have.

## 8. How to reproduce

    cd flarestack
    .venv/bin/python extra/half_turn.py out_v3 --id 176980970

The run fetches the star's files (81 MB) and deletes them again. The last line of the printout is the same
numbers as JSON.

## 9. Corrections and changes

- **24 Nov, 14:15 to 14:38.** On the page since version 59: section 5.3 as a chart of the 14 flares one by
  one, with the three group averages and a table, and the conclusion of section 6 in three short texts. The
  owner decided that the light one turn later (5.5) stays off the page: "It is neither for nor against." It
  tests the patch reading only; a swarm predicts nothing in that window. It stays here.
- **24 Nov.** The first run kept flares and random moments with too little data in the longer record, which
  made its noise look three times larger than it is. Fixed before any number was used.

## 10. Sources

- TESS 2-minute light curves from MAST, as in test 03.
- [Lin and others 2024](https://arxiv.org/abs/2409.02540): the star's period in their catalogue of flare stars
  (its star table at VizieR, as fetched for test 09: 0.61125 days).
