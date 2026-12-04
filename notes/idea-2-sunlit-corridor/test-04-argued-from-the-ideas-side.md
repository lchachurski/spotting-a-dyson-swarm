# Test 04: the paper argued from the idea's side

| | |
|---|---|
| Idea | 2, sunlit corridor |
| Status | done: five rounds of five (round 5 on 2 December, 10:24 to 10:38) |
| Date | 29 and 30 November, 1 and 2 December 2026 |
| Data | saved tables only: `corridor/out*/search.csv`, the per-planet files beside them, and Kepler's list of planets; in round 3 also two saved pictures of light curves (`corridor/out_look/`), in round 4 a third, in round 5 one of them again. Nothing downloaded; in round 4 one paper read on the web (section 10) |
| Cost | machine time: about 23 minutes so far (7 of them one check on made-up light curves; round 3 took under a minute, round 4 under two, round 5 under one). AI work: one sub-agent (306 thousand tokens in round 1, 428 thousand in round 2, 474 thousand in round 3, 512 thousand in round 4, 536 thousand in round 5), one small helper that read a web page in round 4 (29 thousand) and this session's checking and writing |
| Tool | `corridor/extra/advocate/*.py`; printout in `paper-2-sunlit-corridor/advocate_checks.txt` |
| Result in one line | Round 1: six points, five conceded, one in part. Round 2: five points, all conceded, and one side remark refused. The limits now count only planets that the search's own rules can flag: of the 602 planets where somebody could live, under 0.70% have a swarm that blocks 1% of the light and under 1.5% one that blocks 0.1% (they were 0.52% and 1.1%). The subset with a raised mean is chance in 4.6% of trials once the choice among subsets is counted, and two tests on saved numbers speak against lanes there. Round 3: four points, three conceded and one in part, and a refusal of round 2 taken back. The limit of 1.5% holds for swarms at 0.1 to 0.3 of the planet's distance and is 11% at half the distance. The burst behind one of the two objects above the bar shows on a second star at the same moment, so it is not from the star. Round 4: the advocate named three places where I had conceded too much (one taken back, two in part), withdrew three points of its own and raised three new ones, all conceded. Of the 602 planets, 278 are 2.5 Earth radii or larger; for the 324 smaller ones the limits are 1.3% and 2.2%. The other object above the bar is no longer called an instrument drift: its one usable transit sits in a single stretch of data between two gaps. Round 5, the last: two new points, both conceded, and two places where I had conceded too much (one taken back, one in part). The highest score among the planets with shorter periods, K02384.01, rests on one transit of 19. The standard processing can take out an excursion as long as a lane, and whether it would take out a lane is not measured: the abstract now says so, and gives one pair of limits, for the 324 smaller temperate planets (1.3% and 2.2%). |

## 1. Question

Asked by the owner on 29 November: run on the papers of ideas 2 to 4 "the same steps we ran for the first
idea", the first of which is the challenge and defence in rounds (idea 1, test 14). One sub-agent argues for
the idea and challenges the paper; this session answers each point with numbers or concedes; five rounds; the
paper is corrected as we go. The owner's correction of the same morning: one paper at a time.

## 2. What each reading predicts

Not one test but many; each point below says what was checked and what either side expected.

## 3. Data

The saved result tables of tests 01 to 03 and the catalogue of Kepler planets in `corridor/data_catalogs/`.
The light curves are not on disk.

## 4. Method

The advocate (a second instance of the same AI system) read the paper, the notes and the code, was allowed
small read-only computations, and was told to invent no numbers and never to argue for a detection. Each of
its points was checked here against the saved tables before the paper was changed.

**The response calculation** (`extra/advocate/response.py`, new). For every planet a light curve is made that
holds nothing but a lane: the exact overlap of the hole with the star's disc, for the planet's own period,
transit length, mask and listed impact parameter (how far from the middle of the star the planet crosses).
The tool's own fit is run on it at the transit and at the 60 comparison phases, for all seven trial shapes.
That gives, for each fitted height, how much of a lane it picks up. With the heights and the noise measured
for the planet, the score follows for a lane of any depth and distance. This is a standard way to measure a
search's sensitivity when the data themselves are not at hand (a response, or transfer, calculation). It is
checked against the tool's full analysis on eight made-up light curves (`validate_response.py`, 56 comparisons
at scores of 4 to 12): 7% more score in the middle, at most 27%. So a margin of 30% is asked for (it was a
quarter until round 2, see section 9). Since round 2 a lane counts as found only at a trial distance where the
planet has four usable transits, which the search needs before it can flag anything. A permutation test (transit and comparison values swapped at random,
planet by planet) is the other standard method used.

## 5. Results

### 5.1 Round 1 (06:52 to 07:15)

| # | The advocate's point | Outcome |
|---|---|---|
| 1.1 | The limit "under 0.22% of planets" is taken over all planets. Most of them get many times Earth's light, where the idea expects no home and no lane | **Conceded.** Checked: of the 1,385 planets behind that limit, 1,072 get more than 5 times Earth's light (middle value 15 times). For the 602 planets that get 0.2 to 5 times Earth's light, with the new calculation: a swarm at 0.3 of the planet's distance blocking 1% of the light would have reached the bar at 580, one blocking 0.1% at 269. Limits 0.52% and 1.1%. Confirmed planets only (203): 1.5% and 2.6%. Smaller than 1.5 Earths (78): 3.9% and 5.5%. These now lead the abstract, the results and the conclusions |
| 1.2 | The search is held back by Kepler's list of planets, not by the brightness records: the idea's main case, an Earth-sized home of a Sun-like star, is nearly absent from the list, though its lane would be easier to see than the planet | **Conceded.** Checked in the catalogue: 4,725 planets, confirmed or not; 612 get 0.2 to 5 times Earth's light (middle radius 2.4 Earths); 46 of those are smaller than 1.5 Earths around stars of 5,000 K or hotter, 3 of them confirmed. In the paper's own example the lane brightens the star by 490 ppm with ramps of 30 hours, the planet dims it by 84 ppm for 13 hours. The discussion and the conclusions now say that a search of every Kepler star for the brightening itself is the test the idea calls for |
| 1.3 | For short orbits the comparison phases see the lane themselves, so the measured "noise" grows with the lane and the score stops rising. The paper's sensitivity assumed it does not | **Conceded in part.** The effect is real: on a made-up light curve with an orbit of 5.2 days the tool scores 28 for a lane of 10,000 ppm where the first count expected 813. But the score stops rising above the bar, not below it: with the new calculation the number of planets found changes by a few percent only (cool stars, swarm at 0.3, 0.1% of the light: 130 of 158, was 131 of 153). In 1 to 50 planets of a sample no lane reaches the bar however deep; the paper says so |
| 1.4 | "The mean score of all planets is not raised" is weaker and less clean than it sounds: its reach is not stated; 28 planets whose dips leak past the mask pull the mean down; and for one subset the statement is untrue | **Conceded, all three.** Without the 28: +0.01 ± 0.02 at the transits, −0.03 ± 0.02 at the comparison phase. Reach: lanes blocking 0.01% of the light would lift the mean by twice its error only if 4% of the planets on orbits of 20 to 100 days had them, or 13% of the others. The subset: see 5.2 below |
| 1.5 | The discussion lists five doubts and one clause in favour, and three of the doubts are weaker than written | **Conceded.** Rewritten with reasons for and against at equal length. For: shade matters at the 1% the search reaches; panels inside the planet's orbit get eleven times more light per area at 0.3 of its distance, a reason to build inside and keep a lane; the cost is a few panels in 100,000, the stepping aside included (it was counted twice); operators already change satellites for the view from home. Against: builders may not live on a planet; a swarm blocking 0.1% hardly needs a lane; they might want the shade; every panel that crosses must be controlled, though a lasting swarm needs control anyway |
| 1.6 | Swarms closer in than 0.15 of the planet's distance are not tried, though they give the highest top. And a planet that crosses its star off-centre has longer ramps, which pushes ordinary swarms out of the tried range | **Conceded.** The ramp formula for any crossing is now in the paper; the new calculation uses each planet's listed crossing (561 of 2,008 cross more than 0.7 of the way out). The table has a row for a swarm at 0.1 (found for 38%, 74% and 84% of the three samples at 0.1% of the light, against 44%, 81%, 82% at 0.3); at 0.05 it is 12%, 43%, 50%. With real crossings, 11 long-period brightenings at 0.3 last over 10 days (the paper said none) and at 0.15, 91 (it said 39). Adding trial shapes for 0.05 and 0.1 needs the light curves again, which is a download and was not done |

The counts and limits in points 1.1, 1.3 and 1.6 were worked out again in round 2 and are a little weaker
(5.3).

Checked by the advocate and not raised: the two conditions on symmetry and repeats cost little; the high end
of the scores shows no excess at the transits; the two objects above the bar look fairly dismissed. (The
advocate added that the same kind of burst shows on another star on the same date as K05896.01's third
transit. That was written down here unchecked, withdrawn on 30 November, and found to be right on 1 December:
see 5.5 and section 9.)

### 5.2 The subset with a raised mean (from point 1.4)

For the 115 **confirmed** planets on orbits longer than 100 days that get 0.2 to 5 times Earth's light, the
mean score at the longest trial ramps (swarm at 0.15 of the planet's distance) is **+0.27 ± 0.11** at the
transits and −0.17 ± 0.09 at the comparison phase (*Worked out*, `subsets.py`, `limits.py`).

| | |
|---|---|
| Planets with a positive score | 72 of 115 at the transits, 54 at the comparison phase |
| The two ramps | before and after the transit contribute equally (0.27 and 0.27 of the noise) |
| Does it rest on a few planets? | no: +0.20 without the three highest; middle value +0.24 |
| At the other trial distances | +0.27 at 0.2 (difference); nothing at 0.3 to 0.5 |
| Swapping transit and comparison at random, planet by planet | a difference this large in 0.28% of 20,000 trials, for this subset alone, all five distances counted |
| How many subsets were looked at | 18 (three samples, confirmed or all, three classes of light received), after the fact; of 80 combinations with a trial distance, 2 are beyond two errors, both of them this subset; chance gives about 2 |
| The same kind of planet, not confirmed (355) | −0.05 ± 0.07 |
| Confirmed, 0.2 to 5 times Earth's light, orbits of 20 to 100 days (77) | +0.06 ± 0.12 |

What each reading predicts. Lanes at some of these planets: a positive mean, both ramps alike, strongest at
the trial shape nearest the true one, the same at every transit. Chance among 18 subsets: one subset near
three errors is about what to expect. Both fit what is seen. **Not settled, and no evidence for lanes.** It is
the subset the idea itself would name first, which is why it is written down.

What would separate the readings: the brightness records of these 115 stars laid on top of each other around
the transits. A lane has a flat top as long as the transit and straight ramps; a chance excess has no reason
to. That needs the light curves, about 0.8 GB to read (a download: the owner's word is needed).

**Since round 2** (5.3 and 5.4): the stack is withdrawn as a test, the figure of 0.28% holds for this subset
alone (4.6% once the choice among subsets is counted), and two tests on saved numbers speak against lanes.

### 5.3 Round 2 (30 November, 20:09 to 20:37)

All of the advocate's numbers were run again here before anything was changed; they reproduce.

| # | The advocate's point | Outcome |
|---|---|---|
| 2.1 | The limits count planets that the search's own rules cannot flag: its third condition needs four usable transits, and 191 of the 602 temperate planets have fewer at a swarm distance of 0.3 | **Conceded.** The response calculation now counts a lane as found only at a trial distance where the planet has four usable transits or more. For the 602: 428 planets (1% of the light) and 206 (0.1%), so **under 0.70% and under 1.5%** (were 0.52% and 1.1%). Confirmed (203): 1.6% and 2.8%. Smaller than 1.5 Earths (78): 5.0% and 7.1%. All 2,008: 0.17% and 0.23%. The paper says what happens to the 161 temperate planets left out: a lane that blocks 1% would have lifted 150 of them over the bar, and one that blocks 0.1%, 47; such a planet would have been looked at by hand, but the search could not have flagged it |
| 2.2 | The subset of 115 is neither "0.3%" nor "the number that chance gives". One figure is needed that counts the choice among subsets | **Conceded.** Transit and comparison swapped at random, planet by planet, over all 2,008 planets; each time the largest of the same 80 differences is taken (a permutation test with the maximum as the statistic, the standard way to count that many places were looked at). A value as large as the one seen (3.10 errors) comes up in **4.6%** of 4,000 trials; the middle value of the largest is 2.0. The paper gives this figure and drops the other two |
| 2.3 | Tests of the 115 that can be made from saved numbers; none supports lanes. The paper should report the size and the tests, and drop the promise that a stack of the light curves could show a shape | **Conceded**, see 5.4. The stack is withdrawn as a test: it would use the same light and measure the same 10 ppm to 5 ppm, which cannot show a shape |
| 2.4 | A flattened swarm is not considered. The share of light blocked along the planet's plane is the share of the star's output collected, divided by the sine of the swarm's half-angle: eleven times as much for 5 degrees. And against the idea: for panels in the planet's plane the lane costs 6 hours in 72 days, 0.35%, not 3 in 100,000 | **Conceded, both halves** (*Worked out*, geometry only). A swarm that collects 0.1% of the star's output and stays within 5 degrees of the planet's plane shades the planet by about 1%, and whoever sees the transit looks along that plane. The lane then costs 3 in 100,000 divided by that sine: 0.03% for 5 degrees, up to about 0.3% for a ring as thin as the lane. Both are in the paper (prediction and discussion); the abstract says "at little cost", no longer "at almost no cost" |
| 2.5 | Three corrections to the response calculation: (a) the paper's reason for planets in which no lane is ever found is wrong for most; (b) the 23% behind the margin has no script, and a comment says "a fifth"; (c) the catalogue's transit length runs from first to last contact, but a lane's flat top lasts only while the planet's centre is on the disc | **Conceded, all three.** (a) At a swarm distance of 0.5, 37, 56 and 17 planets of the three samples never reach the bar, nearly all (34, 55, 17) because the short ramps lie behind the mask and no score exists; the comparison phases seeing the lane explains the 28 planets of cool stars at 0.05. (b) `validate_response.py` now does the check in the repository: at most 27% too much, so the margin went from a quarter to 30%. (c) The flat top now lasts while the centre is on the disc, which is more than 10% shorter than the listed length for 339 of 2,008 planets |
| side remark | "Worth one clause in the paper: K05775.01 shows the same burst on the date of K05896.01's third transit" | **Refused.** Not in the saved numbers or in the earlier notes. The two planets do have a transit on the same date (day 1,231.9 and 1,232.1 of the mission's count), but K05775.01's fitted heights that day are ordinary (136 ppm at its best swarm distance; test 01: 692 ppm in the less processed data, where K05896.01 has 3,811). So nothing shows an instrument-wide event on that date. The paper no longer says that both objects above the bar have "instrumental causes"; it says that both owe their scores to single transits. **Overturned in round 3: the remark was right, see 5.5** |

Checked by the advocate and found sound: every limit agrees with the printout; the lane geometry in the response calculation; the count of 18 subsets and 80 combinations. Its own check of limb darkening (the star's disc is darker toward the edge; coefficients assumed to be like the Sun's) changes the fitted height by −6% to +19% and makes the top 14% higher at mid-transit for a swarm at 0.3; run again here, and now one sentence in the paper's limitations.

### 5.4 The subset again (point 2.3)

*Worked out*, `limits.py`, from saved numbers of the 115 planets at the longest trial ramps.

| | |
|---|---|
| Size | weighted mean height +10 ± 5 ppm at the transits, −10 ± 5 ppm at the comparison phase. As a lane that is 0.001% to 0.003% of the star's light |
| Quiet against noisy stars | quiet half +0.14 ± 0.17, noisy half +0.39 ± 0.13. Link between score and one over the noise: **+0.01 ± 0.09**. Lanes of about the same height at most planets would give +0.27 (simulated) |
| From transit to transit | odd against even transits of the same planet, 104 planets: link **−0.01 ± 0.10**. If the excess sat in a tenth of the planets it would be +0.45, in a quarter +0.22, in all of them 0.00 (simulated) |
| Other planets of the same stars (48) | −0.14 ± 0.19: nothing |
| Split by company, after the fact | stars with other listed planets (57): +0.45 ± 0.14 against −0.25 ± 0.13 at the comparison phase; single planets (58): +0.08 ± 0.15. The two halves differ by 1.8 errors |

What each reading predicts. Lanes at a few planets: odd and even transits agree. Seen: they do not. Lanes of
similar height at most planets: higher scores around quiet stars. Seen: no such link, about three errors short
of what lanes would give. Chance, or something that grows with a star's noise: no link in either test. So
**both tests speak against lanes** for this subset; what is left for the idea is lanes whose depth happens to
grow with the star's noise, for which there is no reason. The split by company is one more look after the
fact; a lane gives no reason for it either, and it is not in the paper. Not looked into: why planets with
company should score higher.

### 5.5 Round 3 (1 December, 11:56 to 12:16)

The night job was set for 01:10. The Mac's lid was closed at 00:41, so the job could only start at 11:56.

All of the advocate's numbers were run again with my own code before anything was changed (`limits.py`, parts
3.1 and 3.2); they reproduce. Two things that the advocate had only reasoned or read by eye were worked out
here: `wider_lane.py` and `burst_in_pictures.py`.

| # | The advocate's point | Outcome |
|---|---|---|
| the refused remark | Asked what its remark of round 2 rested on, the advocate named a saved picture: `corridor/out_look/K05775.01_epochs.png`, lowest panel, read by eye | **Conceded. My refusal was wrong** (section 9). The points were read back from the two saved pictures (*Worked out*, `burst_in_pictures.py`; accuracy 0.01 days, and one measurement of Kepler lasts 0.02 days). Both stars have their highest point at day 1,231.62 of the mission's count: +3,740 ppm on the star of K05896.01 and +3,400 ppm on the star of K05775.01, in the less processed data, where the points away from the transit scatter by 310 and 420 ppm. In the standard data both then fall to about −2,000 ppm, a fifth of a day later. Two stars and one moment: the burst is not from either star. The paper says so in one sentence. What the telescope did at that hour is *not looked up* |
| the split by company | Agreed: it left the split out on purpose, because neither reading predicts it | Not used by either side |
| 3.1 | The headline limit is given at the swarm distances the search covers best. At half the planet's distance a swarm that blocks 0.1% of the light would have been flagged for 27 of the 602 planets, not 206. The discussion's "at 0.1 to 0.5 of the planet's distance, 0.1% or more" does not hold at 0.5 | **Conceded**, table below. The paper's table now has a row for each distance; the abstract and the conclusions give the limit at 0.5 beside the one at 0.3; the discussion says "0.1 to 0.3 for 0.1% of the light, out to 0.5 for 1%". **Not taken over:** the advocate's count of planets flagged at every one of the four distances (21 and 348, limits 14% and 0.86%). The number of lanes a search expects to flag is an average over the planets' own distances, so it is never below the count at the worst single distance (27 and 356). The joint count would be right only if each swarm sat where its own planet is hardest to search, and nothing suggests that |
| 3.2 | The idea's first case has almost no limit. Only 22 planets are temperate, smaller than 1.5 Earths and confirmed; for them the limits are 19% and 14%. One by one the search did reach them | **Conceded.** 22 planets; a swarm at 0.3 that blocks 0.1% would have been flagged for 16, one that blocks 1% for all 22. Three circle stars of 5,000 K or hotter, the same three as in point 1.2. One by one, the smallest lane that would have been flagged blocks between 0.015% and 0.16% of the star's light: 0.058% for Kepler-452 b, 0.056% for Kepler-442 b, 0.077% for Kepler-62 f, 0.092% for Kepler-186 f. In the paper, in two sentences |
| 3.3 | "Exactly as long as the transit" holds for one design, the narrowest lane. A wider hole is wholly in front of the star for a shorter time: its top is shorter than the transit, and higher. The paper turns look-alikes away for lacking a top of the transit's length, and such a lane lacks it too | **Conceded.** Geometry (*Worked out*): a hole that also keeps lit a zone of m star radii around the planet has a radius of (1 − x + m·x) star radii. Its top lasts while the planet is within (1 − m) star radii of the star's centre, whatever x is, and each ramp lasts (1 − x + m·x)/x transits. For the Moon's orbit around an Earth of the Sun (m = 0.55; the two distances *from memory*): a top of 45% of the transit, hidden inside the planet's dip. Worked out here, where the advocate had reasoned: the search finds such lanes at least as often as the narrowest, because it fits the ramps and the top is higher (second table below). Changed in the paper: abstract, first signature, the geometry, the conclusions; and the look-alikes paragraph now says that the mark holds for the narrowest lane only, and that a wider lane is told from dust by the shape of its ramps alone. Kept: "at most as long as the transit". A hole narrower than the cone would have a longer top, but it would leave the planet partly shaded, which is not this idea |
| 3.4 | Collectors that hover on the pressure of the star's light, instead of circling the star, cannot step aside for the 30 hours a crossing takes. Their lane is a belt kept empty all round the planet's plane, 1.1% of a shell. Whoever sees the transit always looks through that belt, so nothing changes at transit | **Conceded in part.** Right (*Worked out*): the belt is 0.7 star radii high at 0.3 of the planet's distance, 1.1% of a sphere; a crossing lasts 30 hours because the hole passes a collector that stands still at 0.3 of the planet's speed; the hole always lies inside the belt, so a swarm with such a belt shows no change at transit, and the search says nothing about it. The paper now names it. Too strong: "cannot step aside". A collector that turned edge-on would fall, 384,000 km in 30 hours at 0.3 of the Earth's distance from a Sun. But it could drift out of the lane sideways and back: half a million km in 15 days takes a push of under 2% of the star's pull, a mirror tilted by about one degree (*Worked out*; a collector that only absorbs light gets no sideways push this way). So hovering collectors could also keep a lane that turns with the planet, with the same signature. The belt is the simpler design, since nothing ever has to move, and it is the one the search cannot see |

The 602 temperate planets by swarm distance (*Worked out*, `limits.py` part 3.1; four usable transits, margin of 30%):

| Swarm at (planet's distance = 1) | 0.05 | 0.1 | 0.2 | 0.3 | 0.5 |
|---|---|---|---|---|---|
| Flagged if it blocks 0.1% of the light | 74 | 200 | 255 | 206 | 27 |
| Limit on the share of such planets | 4.1% | 1.5% | 1.2% | 1.5% | 11% |
| Flagged if it blocks 1% | 384 | 417 | 430 | 428 | 356 |
| Limit | 0.78% | 0.72% | 0.70% | 0.70% | 0.84% |

Lanes wider than the planet needs (*Worked out*, `wider_lane.py`; the 602 temperate planets, swarm at 0.3):

| Lane | Hole (star radii) | Top lasts (central transit) | Top height | Flagged at 0.1% / 1% of the light |
|---|---|---|---|---|
| The narrowest | 0.70 | as long as the transit | 0.49 of the share blocked | 206 / 428 |
| 10% wider | 0.77 | 77% of it | 0.59 | 232 / 429 |
| Keeps a Moon-like orbit lit | 0.87 | 45% of it | 0.75 | 265 / 431 |

With the swarm at 0.2 the three rows give 255, 275 and 282 planets at 0.1% of the light. The first row is the
paper's own count, which checks the new script against the old one.

### 5.6 Round 4 (1 December, 20:05 to 20:32)

From this round the advocate also says where I conceded too much and withdraws points it no longer holds. All
of its numbers were run again with my own code before anything was changed (`round4.py`, `wider_lane.py`);
they reproduce, with one count two planets higher here because the advocate had used a shortcut.

**Where I had conceded too much, as the advocate sees it**

| Concession | The advocate's reason | Outcome |
|---|---|---|
| 2.1, four usable transits | Of the 161 temperate planets left out, 144 have three usable transits, 13 two and 4 one. Three can be compared with each other, as the paper did by hand for K05896.01. Counting three or more: 562 and 242 planets, limits 0.53% and 1.2% | **Taken back in part.** Confirmed: 144, 13 and 4. A lane reaches the bar at a trial distance with three or more usable transits for 562 planets (1% of the light) and 244 (0.1%), limits **0.53% and 1.2%** (first table below). The headline stays with four: that rule was written into the tool before the search ran (`search.py`: fewer than four, no flag), and a comparison by hand has no criterion fixed beforehand. But the paper no longer says that such a planet "could not have been flagged": it gives the three-transit count and its limits beside the rule's, and says that the two objects above the bar were compared by hand |
| 1.4, 2.2, 2.3: the subset of 115 | Chance gives it in 4.6% of trials and two tests speak against it, yet it fills over 200 words | **Taken back in part.** The paragraph went from 307 words to 165. Kept: the two means, the size (10 ± 5 ppm), that it is one of 18 subsets looked at after the fact, the 4.6%, the two tests with what lanes would give, "not evidence for lanes". Dropped from the paper (they stay in 5.2 and 5.4 here): the count of positive planets, the two ramps, the depth as a lane, the three comparison groups, the sentence on the stack. Not cut to two sentences: a reader needs the numbers to judge. Made exact on the way: the "80 differences" are the combinations of 18 subsets and 5 distances that rest on 30 planets or more (18 times 5 is 90) |
| 3.3 in the abstract | "Or less for a lane wider than the planet needs" describes a case that is found at least as often, and it is not always true: a lane that keeps lit a zone beyond two star radii has a top longer than the transit | **Taken back, and my geometry of round 3 corrected** (section 9). The advocate is right (*Worked out*, and checked on the computed curve in `wider_lane.py`). My formula holds only while the hole is smaller than the star's disc, a zone of less than one star radius. Beyond that the whole disc is seen through the hole: the top is the full share blocked, it lasts (m − 1) transits for a zone of m star radii, longer than the transit beyond two, and each ramp lasts 1/x transits. The abstract and the conclusions describe the narrowest lane again, which is how the abstract defines the lane; the geometry section carries both cases; "shorter for a wider one" is gone from the first signature and from the look-alikes. Such lanes are found more often (third table below) |

**Withdrawn by the advocate:** "cannot step aside" in 3.4 (my figure of 2% settles it); the joint count over all
distances in 3.1 (averaging over distances is right); 2.1 in its strong form (above).

**New points**

| # | The advocate's point | Outcome |
|---|---|---|
| 4.1 | "Planets on which someone could live" includes giants. Of the 602, 117 are 4 Earth radii or larger and 161 lie between 2.5 and 4. Those 278 supply 188 of the 428 planets behind the 0.70% and 71 of the 206 behind the 1.5%. Below 2.5 Earth radii (324 planets, 100 confirmed): 240 and 135, limits 1.3% and 2.2% | **Conceded.** Every number reproduces (second table below; `round4.py` part 2). The cut at 2.5 is the advocate's; round 1's printout already had the same cut (`subsets.py`). In the paper: the abstract gives the limits for the 324 smaller planets in a bracket; section 5.2 says that 278 of the 602 are 2.5 Earth radii or larger, where a home would be a moon and the lane wider; the conclusions give the counts. Worked out as well: for those 278 a wider lane is found more often than the narrowest (71, 102 and 133 planets at 0.1% of the light: narrowest, Moon-like orbit kept lit, zone of two star radii) |
| 4.2 | K01192.01, one of the two objects above the bar, is set aside partly by an argument that both readings predict: "the standard processing removes the ramp, so it is an instrument drift". At a swarm distance of 0.15 its brightening would last over 10 days, where the paper itself says the processing may remove a real one. Two saved facts do separate the readings: the record resumes about 7 days before mid-transit after a gap (the saved picture, by eye), and in the less processed data the two transits give 2,237 and 193 ppm at 0.3 | **Conceded.** The reason in the paper was one that both readings predict. Checked: the trial brightening lasts 14.5 days; the saved file of the less processed data has 2,237 and 193 ppm for the two transits at 0.3 (standard data: −46 and 272). The picture, read by pixel (`round4.py` part 3): the binned averages stop 11.3 days before mid-transit and resume 6.5 days before it; they stop again 5.3 days after it and resume 7.7 days after. So the data inside the trial brightening are one stretch between two gaps, and the baseline lies beyond a gap on either side: the fit cannot tell a brightening from a drift of that stretch. The paper gives these as the reasons and no longer says "an instrumental drift". **A limit on the picture:** its heights (13,500 ppm falling to 2,000 across the stretch) are measured from a curve fitted to the data after the second gap and carried back over both gaps, so only its times are used. *From memory, not looked up:* the first gap is the break between the mission's first and second quarters and the second a safe mode |
| 4.3 | A reason for the idea is missing. By the paper's own factor of eleven, a flagged lane at 0.1% of the light can belong to a swarm that collects about a hundredth of a percent of the star's output. Say what searches for waste heat reach beside it, with a citation, or leave it out | **Conceded**, with a source opened today. A swarm that stays within 5 degrees of the planet's plane and blocks 0.1% along it collects 0.1% divided by 11.5, that is 0.009% of the star's output (*Worked out* from the paper's section 2.2); one that surrounds the star, 0.1%. A search for waste heat among about five million stars (Suazo and others 2024, *Known*, read today, section 10) used models whose swarms cover a tenth of the star or more, in its words "equal to or greater than 0.1". One sentence in the paper's discussion. It compares what each method can see, not how many stars each has looked at |

**Found while checking 4.2 (my own).** The paper said the fit uses a polynomial "in each uninterrupted stretch
of data". For the standard data the tool fits one polynomial per quarter; only the less processed data get a
new one after every gap (`corridor.py`, `read_star`). Corrected in the method section. It matters for
K01192.01: in the standard data the stretch before the second gap shares one polynomial with the data after it.

Usable transits (*Worked out*, `round4.py` part 1; the 602 temperate planets, margin of 30%; a lane counts at a
trial distance with at least so many usable transits; limit in brackets):

| Swarm | Light blocked | Four (the rule) | Three | Two | Any |
|---|---|---|---|---|---|
| at 0.3 | 0.1% | 206 (1.5%) | 244 (1.2%) | 252 | 253 |
| at 0.3 | 1% | 428 (0.70%) | 562 (0.53%) | 575 | 578 |
| at 0.5 | 0.1% | 27 (11%) | 32 (9.4%) | 33 | 33 |
| at 0.5 | 1% | 357 (0.84%) | 468 (0.64%) | 481 | 484 |

Two cells of the paper's table are one planet lower than this direct count (356 against 357 here, and 417
against 418 for a swarm at 0.1). The table takes the smallest lane that reaches the bar from a search that is
accurate to 2%, so a planet right at 1% can fall on either side. Not changed; no limit moves.

By size (*Worked out*, `round4.py` part 2; the rule of four, swarm at 0.3):

| Radius (Earth = 1) | Planets (confirmed) | Flagged at 0.1% | Limit | Flagged at 1% | Limit |
|---|---|---|---|---|---|
| below 1.5 | 78 (22) | 42 | 7.1% | 60 | 5.0% |
| 1.5 to 2.5 | 246 (78) | 93 | 3.2% | 180 | 1.7% |
| **below 2.5** | 324 (100) | 135 | **2.2%** | 240 | **1.3%** |
| 2.5 to 4 | 161 (65) | 38 | 7.9% | 109 | 2.8% |
| 4 and above | 117 (38) | 33 | 9.1% | 79 | 3.8% |
| all | 602 (203) | 206 | 1.5% | 428 | 0.70% |

Lanes wider than the planet needs, all cases (*Worked out*, `wider_lane.py`; swarm at 0.3; durations in units
of a central transit, measured on the computed curve):

| Lane | Zone kept lit (star radii) | Hole | Top lasts | Each ramp | Top height (share blocked = 1) | Flagged at 0.1%: of 602 / of the 278 larger planets | At 1%, of 602 |
|---|---|---|---|---|---|---|---|
| The narrowest | 0 | 0.70 | 1.00 | 2.33 | 0.49 | 206 / 71 | 428 |
| 10% wider | 0.23 | 0.77 | 0.77 | 2.57 | 0.59 | 232 / 85 | 429 |
| Keeps a Moon-like orbit lit | 0.55 | 0.87 | 0.45 | 2.89 | 0.75 | 265 / 102 | 431 |
| Hole as large as the disc | 1 | 1.00 | 0 | 3.33 | 1.00 | 289 / 113 | 431 |
| Zone of two star radii | 2 | 1.30 | 1.00 | 3.33 | 1.00 | 333 / 133 | 432 |
| Zone of three star radii | 3 | 1.60 | 2.00 | 3.33 | 1.00 | 347 / 138 | 431 |

With the swarm at 0.2 the counts at 0.1% of the light rise the same way (255 to 322). At 1% the widest lane
there is found for two planets fewer than the narrowest (428 against 430), so the paper says "more often" for
0.1% only.

### 5.7 Round 5, the last (2 December, 10:24 to 10:38)

The job was set for 01:12 and fired at 01:34. I announced the round and ended my turn without sending the
request; the Mac then slept, and the request went out at 10:24, inside the hours the job allowed itself
(section 9). All of the advocate's numbers were run again with my own code before anything was changed
(`round5.py`). They reproduce; one count is six planets lower here (243 against 249), because the advocate
read the saved table and I counted directly. The limit is 1.2% either way.

**New points**

| # | The advocate's point | Outcome |
|---|---|---|
| 5.1 | The highest score among the planets with shorter periods, K02384.01 (5.04), is turned away by one chance draw, not by its transits. The chance draws of its sample run 5.43, 4.10, 4.02; without the first the bar is 5.00 and the object passes every check (before 79, after 136 ppm; early half 62, late half 148). Its 19 transits: 15 up, median 70 ppm, one at 1,156, the other 18 average 66. The catalogue lists 39.8 Earth radii and a grazing path: a companion star. Treat it transit by transit and name both readings, chance or a binary | **Conceded, with one thing found on the way.** Every number reproduces (first table below). Found (*Worked out*): the last of its 19 transits gives 1,156 ppm and is the highest at every other trial distance too (556, 704 and 1,878 ppm). The other 18 average 66 ppm, 14 of them up. That is a score of about 3.1 (estimated from the saved heights, because the light curve is not on disk), and 22 planets and 13 chance draws of that sample reach 3.1. So the object is like the two above the bar: one transit carries it. Not conceded: leaving the highest chance draw out. It belongs to another planet (K06516.02) and is the very thing that shows such scores come without a lane. In the paper the half-sentence "is below the highest control of its sample" gives way to what the bar rests on, the transits, and the catalogue's grazing companion of 40 Earth radii (a binary on a stretched orbit can brighten by itself). Its light curve was not looked at (one star, 7.5 MB, a download) |
| 5.2 | Every limit rests on the standard processing of the light curves, and "it should survive" (paper, section 5.3) is not what a saved picture suggests. In `corridor/out_look/K05775.01_epochs.png`, top panel, the less processed data sit about 1,500 ppm high for about two days around the transit and the standard data are flat. No lane, because it starts abruptly; but the processing takes out a two-day excursion beside a transit. Ask: "may survive", the test named in limitation 3, a few words of condition on the abstract's limits | **Conceded.** Read by pixel (second table below): 1.4 days before mid-transit the less processed data step up by about 2,100 ppm within a tenth of a day, stay near 1,500 to 1,600 ppm until the transit and return over three days; the standard data stay between −70 and +220 ppm. The tool's own heights for that transit, at the trial distance 0.3: 1,792 ppm in the less processed data, 351 in the standard data (test 01, section 5.6, already lists them). A lane of a swarm at 0.3 would span 1.47 days either side of mid-transit, so the excursion has a lane's length; a step followed by a slow return is not a lane's shape. What the picture does not show: that the processing would take out a brightening that no other star shares. In the paper: "should survive" is now "may survive", with this case beside it; limitation 3 says that every limit depends on it and names the test; the abstract and the conclusions carry the condition |

**Where I had conceded too much, as the advocate sees it**

| Concession | The advocate's reason | Outcome |
|---|---|---|
| 2.5, the margin of 30% | It is the worst of 56 comparisons and is applied to every planet; the median is 7%. At 7%, 249 planets are flagged at 0.1% of the light instead of 207 (limits 1.2% and 1.5%); at 1% of the light the margin changes nothing | **Taken back in part.** By direct count 243 at 7% against 206 at 30%, and 260 with no margin (third table below); for the 324 smaller planets 156 against 135 (limits 1.9% and 2.2%). The headline keeps 30%: a limit has to hold in the worst case seen, and the comparison rests on eight made-up light curves only. The paper now gives the counts at 7% beside it (section 5.2) |
| 1.1, 3.1 and 4.1 together | The abstract carries three pairs of limits and two counts, the conclusions six counts. One pair, for the 324 smaller planets, and "weaker at half the distance" carry it; the rest is in section 5.2 | **Taken back.** The abstract and the conclusions now give one pair: 240 and 135 of the 324 temperate planets below 2.5 Earth radii, limits 1.3% and 2.2%, with the condition of point 5.2, and "weaker at half the planet's distance" in words. The pair for all 602 planets (0.70% and 1.5%) and the limits by distance stay in section 5.2 and in the table. Checked for the 324 by distance: 1.26% and 2.3% at a swarm distance of 0.1, 1.24% and 1.9% at 0.2, 1.5% and 23% at 0.5 |

**Withdrawn by the advocate:** its wording of round 3, "at most as long as the transit" (the corrected geometry
of round 4 stands).

**The advocate's closing statement** (its three lines, shortened)

- Solid: the geometry of the signature; that no planet shows the ramps; limits that name their planets, their
  distance, their rule and their margin; the subset found after the fact, reported with its odds.
- Weakest: what the standard processing does to a brightening of days, unmeasured under every limit; then
  thresholds that rest on single chance draws, and a response calculation checked on eight made-up light
  curves only.
- The idea still needs: a search of every Kepler star for the brightening itself, since the lane outshines the
  planet that would time it; the measurement of the processing; and a reader from outside.

I agree with all three lines. Each weak point is named in the paper's limitations (items 1 to 3).

**K02384.01** (`round5.py`, part 1; candidate, period 62.68 days, transit 2.33 hours, depth 399 ppm; the
catalogue lists a radius of 39.8 Earths, an impact parameter of 1.095, and a star of 7,058 K and 3.1 solar radii)

| | |
|---|---|
| Sample with periods of 20 to 100 days | 1,161 planets; bar 5.93 = highest chance draw 5.43 + 0.5; the next chance draws 4.10, 4.02, 3.70 |
| Highest scores at the transits | 5.04 (K02384.01), 4.71, 4.67 |
| Its score | 5.04 at the trial distance 0.3: 106.8 ppm, noise 20.7 ppm, 19 usable transits |
| The checks | before 79.3, after 135.9 ppm; early half 62.0, late half 147.5; at a bar of 5.00 the tool's verdict is a pass |
| Each transit (ppm) | 137, 14, −6, 70, 1, 187, 33, −32, 88, 10, 166, 17, 156, 0, 134, 108, −39, 152, 1,156 |
| Without the last | mean 66.4, median 51.2, 14 of 18 up, 3.8 times its own error; score about 3.1 |
| How common 3.1 is in that sample | 22 scores at the transits, 13 chance draws |

The 22 against 13 is 1.5 times its counting error: *not settled*, and not looked into.

**The first transit of K05775.01 in the saved picture** (`round5.py`, part 2; averages of the points read back,
in ppm; one pixel is 0.013 days and 85 ppm)

| Time from mid-transit | Less processed | Standard |
|---|---|---|
| −3.4 to −2.5 days | +256 | +20 |
| −2.5 to −1.5 | −550 | −66 |
| −1.5 to −1.4 | −655 | |
| −1.4 to −1.0 | +1,510 to +1,610 | +58 (−1.5 to −1.0) |
| −1.0 to −0.3 | +1,591 | +179 |
| +0.3 to +1.0 | +904 | +218 |
| +1.0 to +1.5 | +559 | +95 |
| +1.5 to +2.5 | +233 | −28 |
| +2.5 to +3.4 | −174 | −19 |

**The margin** (`round5.py`, part 3; planets in which a lane is flagged, rule of four usable transits; the limit
is 3.0 divided by the count)

| Planets | Swarm at | Light blocked | No margin | 7% (median) | 17% (nine in ten) | 30% (the paper) |
|---|---|---|---|---|---|---|
| all 602 | 0.1 | 0.1% | 248 (1.21%) | 238 (1.26%) | 224 (1.34%) | 200 (1.50%) |
| all 602 | 0.2 | 0.1% | 302 (0.99%) | 293 (1.02%) | 276 (1.09%) | 255 (1.18%) |
| all 602 | 0.3 | 0.1% | 260 (1.15%) | 243 (1.23%) | 226 (1.33%) | 206 (1.46%) |
| all 602 | 0.5 | 0.1% | 57 (5.3%) | 48 (6.3%) | 36 (8.3%) | 27 (11%) |
| all 602 | 0.3 | 1% | 430 (0.70%) | 429 (0.70%) | 428 (0.70%) | 428 (0.70%) |
| the 324 below 2.5 Earth radii | 0.3 | 0.1% | 164 (1.83%) | 156 (1.92%) | 143 (2.10%) | 135 (2.22%) |
| the 324 below 2.5 Earth radii | 0.3 | 1% | 240 (1.25%) | 240 | 240 | 240 (1.25%) |
| the 324 below 2.5 Earth radii | 0.5 | 0.1% | 31 (9.7%) | 26 (12%) | 18 (17%) | 13 (23%) |

## 6. What it rules out, and what it cannot

- Stands: no planet shows a lane that passes the checks.
- Limits, for the planets where the idea applies (602), since round 2: under 0.70% have a swarm at 0.3 of the
  planet's distance that blocks 1% of the light; under 1.5% one that blocks 0.1%. They count only planets with
  four usable transits or more. Since round 3, by distance: the 1.5% holds for swarms at 0.1 to 0.3 of the
  planet's distance and is 11% at 0.5; the limit for 1% of the light stays between 0.70% and 0.84%.
- For the idea's first case, planets that are temperate, small and confirmed (22), there is no limit worth the
  name on the kind (19% and 14%). Each of them was reached: a lane of a swarm at 0.3 that blocks 0.16% of the
  light would have been flagged in every one.
- A lane wider than the planet needs is covered better than the narrowest when the swarm blocks 0.1% of the
  light, and as well when it blocks 1% (round 4: also for holes larger than the star's disc).
- Since round 4, by size: 278 of the 602 temperate planets are 2.5 Earth radii or larger, where a home would be
  a moon. For the 324 smaller ones the limits are 1.3% (1% of the light) and 2.2% (0.1%).
- Since round 4: counted with three usable transits, which can be compared by hand, the limits for the 602 are
  0.53% and 1.2%. The paper's headline keeps the rule of four.
- Since round 4: K01192.01, one of the two objects above the bar, is not called an instrument drift any more.
  What stands: its score rests on one transit whose data are a single stretch between two gaps, and the less
  processed data give 2,237 and 193 ppm for its two transits. It cannot be told from a drift, and it is not the
  same at every transit.
- A swarm that hugs the planet's plane is covered better than its size suggests: the search's 1% of light
  blocked along the plane is a swarm that collects about 0.1% of the star's output if it stays within 5 degrees.
- Not covered, now said in the paper: swarms closer in than about 0.1 of the planet's distance (found for a
  half or less at 0.05); small planets of Sun-like stars that Kepler did not list; planets that do not cross
  their star as we see it; and, since round 3, collectors that hover instead of circling the star, if the belt
  that the lane sweeps is left empty for good.

- Since round 5, the final state of the paper's headline: the abstract and the conclusions give one pair of
  limits, for the 324 temperate planets below 2.5 Earth radii (1.3% and 2.2%, swarm at 0.3 of the planet's
  distance), under a condition: that the standard processing of the light curves leaves the brightening
  intact. The limits for all 602 and by distance stay in the paper's section 5.2.
- Since round 5: with the median disagreement of the response calculation (7%) in place of the largest (30%),
  the limits for 0.1% of the light are 1.2% (602 planets) and 1.9% (324). The headline keeps 30%.
- Since round 5: the highest score among the 1,319 planets with shorter periods (K02384.01, 5.04) rests on one
  transit of 19, like the two objects above the bar. Without it the score is about 3.1.
- **What the debate could not settle:** what the standard processing does to a lane. One saved case shows it
  taking out a step of 0.2% that lasts as long as a lane would (5.7). A lane differs from that step in shape
  and in not being shared by other stars, and no saved number says how much of it would be left. Every limit
  above holds only if the answer is "nearly all".

## 7. Open points

- ~~The stack of the 115 confirmed planets (5.2).~~ Withdrawn in round 2: it cannot show a shape at 10 ± 5 ppm.
  The download of about 0.8 GB is no longer asked for.
- Why the planets with company score higher (5.4). Not looked into.
- Trial shapes for swarms at 0.05 and 0.1. Needs the light curves again.
- The burst at day 1,231.62 (5.5). It is read from two saved pictures. The light curves of the two stars for
  that quarter are about 1 MB to read (two files; a download: the owner's word is needed). They would give the
  burst directly, and the files' own flags may say what the telescope did at that hour.
- A source for collectors that hover on light pressure. The idea is Robert Forward's "statite" (*not looked
  up*, from memory); it has to be opened before the paper cites it. The paper names the design without a
  citation for now.
- What the telescope did around K01192.01's first transit (days 165 to 184 of the mission's count). The quarter
  break and the safe mode are from memory. The star's light curve would show both gaps directly (one star, about
  7 MB; a download: the owner's word is needed).
- A search of every Kepler star for the brightening itself. About 1 TB to read (idea README).

- **The measurement of the processing** (5.7, point 5.2; the weakest point of the paper by the advocate's
  closing statement and by mine). Pass a light curve that holds only a lane through the same correction, with
  the mission's basis vectors. A download whose size is not yet known; the owner's word is needed, with numbers
  first.
- K02384.01's light curve (5.7, point 5.1): what its last transit holds, and whether the object is a binary.
  One star, 7.5 MB by the saved record; a download: the owner's word is needed.
- In the sample with periods of 20 to 100 days, 22 planets score 3.1 or more at their transits and 13 chance
  draws do. The difference is 1.5 times its counting error. Not looked into.
- A reader from outside: the debate argues for the idea and is not a review.

## 8. How to reproduce

    cd corridor
    ../flarestack/.venv/bin/python extra/advocate/subsets.py
    ../flarestack/.venv/bin/python extra/advocate/response.py      # 80 seconds on 8 cores; writes extra/advocate/response.csv
    ../flarestack/.venv/bin/python extra/advocate/limits.py
    ../flarestack/.venv/bin/python extra/advocate/validate_response.py   # seven minutes; printout saved beside it
    ../flarestack/.venv/bin/python -B extra/advocate/wider_lane.py       # 40 seconds on 8 cores
    ../flarestack/.venv/bin/python -B extra/advocate/round4.py           # 20 seconds on 8 cores; reads one picture in out_look/
    ../flarestack/.venv/bin/python -B extra/advocate/round5.py           # 15 seconds on 8 cores; reads one picture in out_look/
    ../flarestack/.venv/bin/python -B extra/advocate/burst_in_pictures.py   # reads two pictures in out_look/

## 9. Corrections and changes

- **29 Nov, 07:10.** While rewriting the table of the paper I put in a count that I had not computed (80
  planets for the temperate planets at 0.03% of the light). The computed value is 20. Caught on re-reading,
  before the paper was committed; the number printout now carries that column.

- **29 Nov, 07:13.** The request for round 2 went out and the advocate stopped at once: the week's allowance
  for this model was used up (it reset on Monday 30 November at 07:00). Nothing was lost; the advocate keeps
  its record and continues from my answers to round 1.

- **30 Nov, 20:30.** The margin. The paper said that the response calculation gave "up to 23% more score" on
  two made-up light curves. That check had been run by hand and was not in the repository, and a comment in the
  code said "a fifth". Done again as a script on eight light curves: at most 27%. The margin is now 30%, and
  every count was worked out again.

- **30 Nov, 20:33.** A remark of the advocate written down unchecked. Round 1's list of things "checked and
  not raised" said that another star shows the same burst on the date of K05896.01's third transit. Nothing on
  disk shows that (5.3, side remark). The paper's abstract and conclusions had called both objects above the
  bar "instrumental"; for K05896.01 the cause of the burst is not known. Both now say "single transits".

- **1 Dec, 12:05.** My refusal of 30 November was wrong. I had turned down the advocate's remark that
  K05775.01 shows the same burst as K05896.01 with the words "nothing on disk shows it", after looking at the
  fitted heights and the earlier notes. I had not opened the pictures in `corridor/out_look/`, which this
  project made on 14 November for test 01. The picture of K05775.01 shows the burst plainly; nobody had set its
  date beside K05896.01's until the advocate did. The fitted heights hide it because the burst lasts a third of
  a day and the ramps fitted for that planet last up to three days. Read back from the pictures, both stars
  peak at day 1,231.62 (5.5). So the entry above (30 Nov, 20:33) is itself corrected: the remark stands, and
  the paper has the clause the advocate asked for. What I take from it: "on disk" includes the pictures.

- **1 Dec, 20:20.** My geometry of round 3 for wider lanes was incomplete. I wrote that a wider lane has a
  shorter top. That holds only while the hole is smaller than the star's disc. A lane that keeps lit a zone of
  more than two star radii has a top longer than the transit. The wrong half-sentence stood in the abstract,
  the first signature, the look-alikes and the conclusions from round 3 to round 4, about eight hours; the
  public page never had it. The advocate caught it; the formula is now checked on the computed curve.

- **1 Dec, 20:25.** The method section said a polynomial is fitted "in each uninterrupted stretch of data".
  For the standard data it is one per quarter. Found while checking point 4.2; corrected.

- **1 Dec, 20:25.** K01192.01 had been called "an instrument drift" since test 01 (14 November), because the
  standard processing removes most of a ramp that the less processed data show. For a brightening of 14.5
  days that argument does not separate the readings (point 4.2). The paper now gives the gaps and the two
  transits as the reasons. Test 01's note keeps its wording, with a pointer to this entry.

- **2 Dec, 01:36.** The request for round 5 was announced and not sent: I ended my turn after the
  announcement. The Mac slept, and the request went out at 10:24. No result is affected; the round is nine
  hours late.

- **2 Dec, 10:35.** "It should survive in that band" stood in the paper's section on the processing since
  the first draft (29 November). It is now "it may survive": a saved case shows the processing taking out an
  excursion as long as a lane (5.7, point 5.2). The abstract's limits had no condition on this until today.

- **2 Dec, 10:35.** "Is below the highest control of its sample" was all the paper said of K02384.01 since
  the first draft. One chance draw sets that bar, and the object's score rests on one transit of 19 (5.7,
  point 5.1). Neither had been looked at; test 02 (14 November) only gave the score.

- **2 Dec, 10:35.** Test 01's note says "K05775.01 is weak in both" kinds of data. In the less processed data
  its score is 7.15 (1,792, 256 and 692 ppm at its three transits); it is weak in the standard data only. The
  table in that note has the numbers right. A pointer is added there.

- **2 Dec, 20:05 to 20:26, after the debate.** The paper was shortened in two passes
  (`paper-2-sunlit-corridor/shortening-notes.md`). Nothing that this debate put in was taken out. One thing
  moved: the paper's table of planets in which a lane would have been flagged no longer has rows for the
  three samples (point 1.6 and the tables above refer to them). Figure 3 shows those, the text gives the
  fractions, and `numbers.txt` has the counts. The table now holds the 602 temperate planets and the 324
  below 2.5 Earth radii, at four swarm distances, so the abstract's counts (240 and 135) and the limits at
  half the planet's distance (1.5% and 23% for the 324) stand in the results for the first time.

## 10. Sources

Kepler's list of planets: [NASA Exoplanet Archive](https://exoplanetarchive.ipac.caltech.edu/).

New in round 4, opened on 1 December 2026: M. Suazo and others, "Project Hephaistos II. Dyson sphere candidates
from Gaia DR3, 2MASS, and WISE", MNRAS 531, 695 (2024), [arXiv:2405.02927](https://arxiv.org/abs/2405.02927).
Read: the abstract and sections 1 to 2.4 of the arXiv version (the page was cut off after that). Used for one
fact: the search's models have swarms that cover a tenth of the star or more (its section 2.2), and about five
million stars were searched (abstract).

Round 5 opened no new source.
