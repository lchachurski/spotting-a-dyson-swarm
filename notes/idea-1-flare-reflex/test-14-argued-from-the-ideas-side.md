# Test 14: the paper argued from the idea's side

| | |
|---|---|
| Idea | 1, flare reflex |
| Status | done: five rounds |
| Date | 28 November 2026 |
| Data | saved records only: the tables and stacks of tests 09, 12 and 13. Nothing downloaded |
| Cost | machine time: about 3 minutes in all (every check takes seconds). AI work: one sub-agent, 69 minutes of its running time, its counter ended near 570 thousand tokens; this session's checking and writing on top. No money |
| Tool | `flarestack/extra/advocate/*.py`; printout in `paper/advocate_checks.txt` |
| Result in one line | 24 points in five rounds: 18 conceded, 5 conceded in part, 1 refused. The paper now states the case against the idea more carefully: softer in eleven places where a point did not hold, harder in five where the idea's own marks turned out ordinary. The search's result is unchanged: no star passes, nothing is a detection, and nothing in the data requires a swarm. For TIC 176980970 the search could neither flag nor refute a step of its size; a test on new flares is now written down. |

## 1. Question

Asked by the owner on 28 November: "it is a little bit annoying that you are always only focusing on
disproving my claims and not really trying to find another claim". The experiment the owner set: one
sub-agent argues for the idea, looks for creative explanations ("better ones than I did") and challenges the
paper's chance calculations; the main session answers each point with numbers or concedes; five rounds; the
paper is corrected as we go.

## 2. What each reading predicts

Not one test but many; each point below says what was checked and what either side expected.

## 3. Data

The saved tables of the first and the final search, the saved stacks of single stars, and the saved simulated
searches of test 12 (`flarestack/out_luck/`).

## 4. Method

The advocate (a second instance of the same AI system) read the paper, the notes and the code, was allowed
small read-only computations, and was told to invent no numbers and not to argue for a detection. Each of its
points was checked here against the saved records before the paper was changed. A simulated control, a
permutation test (the same end times dealt out again among the same stars) and chi-square comparisons of
shapes are the standard methods used.

## 5. Results

### 5.1 Round 1 (19:27 to 20:20)

| # | The advocate's point | Outcome |
|---|---|---|
| 1 | "Fragile" and "not flagged by the final search" fit a real step as well as a lucky one | **Conceded.** By the paper's own scaling a real step of this height scores about 7.4 with 14 flares: at the first pass mark (6.67), below the final one (9.2). In this star the final search finds a fake 6-hour step only from 0.2% up, and an 8-hour one never. The two halves of the record differ by 1.6 sigma (804 ± 489 and 1,936 ± 489 ppm). *Worked out* |
| 2a | The introduction still said the end at half a turn "points to an origin on the star" | **Conceded.** A leftover of the order withdrawn at 17:10; removed |
| 2b | A third case is missing: a hold timed by the turn. The collectors stand down together when the flare's site has set for the last collector that saw it: half a turn, the same after every flare | **Accepted as a reading, not as support.** It was thought of after seeing the match. It gives 7.5 h for a swarm 24 million km out and 8.4 h at 6 million km. Across the sample, ends do not gather at half a turn: 38 of 251 TESS stars within half an hour of it, 30 ± 5 expected (chance 0.07); 2 of 11 at scores of 5 and more, 1.8 expected. *Worked out*; the reading itself is a *Guess* |
| 2c | Drop the half-turn rule | **Not done.** It decides no star (test 13, section 5.2); the paper says what it shuts out. Running again without it: 1.5 hours of machine time and new numbers throughout |
| 3 | The 27% is carried by other stars; this star's own afterglow almost never does it | **Conceded in part.** Ten stars give 38% of the simulated passes; 92% of the stars give none, this one among them. A passing star as far above its own simulated afterglows as this one (4.0 spreads): 10% of simulated searches (3.5% if it must also score 7.92). But the real sky holds 13 stars that far above their own simulated afterglows where the simulations hold 1.7: the model does not describe every star. The other 12 fail the checks. *Worked out* |
| 4 | The "three weak signs" of a swing at the turn period are one, and tied to the baseline | **Conceded.** The search's baseline runs through 12 to 20 h, so a dip at 12 to 17 h forces a rise at 17 to 20 h. With a baseline from before the flare and from 24 to 29.5 h (test 11): −91 ± 362 ppm at 7.5 to 14.7 h, +419 ± 350 one turn later. *Known* from test 11 |
| 5 | KIC 6219880: equal height is what the idea predicts; equal length is not | **Conceded in part.** Before 5 h: 156, 242 and 255 ppm (± 68) in three groups by flare energy. "One height" beats "grows with energy" (chi-square 11.2 against 26.3), but only because of the largest flare; without it the two fit equally. After 5 h the light does grow with flare energy (3.1 sigma). So: not a step of one length; a hold that lasts longer after bigger flares is not ruled out, and the search cannot test it. "Explained" is withdrawn. *Worked out* |
| 6 | Five stars above the pass mark were never looked at; TIC 404012623 looks like a step | **Conceded.** First look: three decline steadily, one is a hump. TIC 404012623: 0.29% until 5.5 h in 10 flares, then nothing; flare energies within a factor of 3.4; not examined further. *Worked out*, a first look only |

Found on the way: the paper's hourly numbers for TIC 176980970 could not be reproduced from the saved record.
Replaced: 1,590, 1,340, 1,780 and 1,130 ppm from 3 to 7 h; +1,750 ppm in the half hour before 7.5 h and −400
after it.

### 5.2 Round 2 (20:21 to 20:38)

| # | The advocate's point | Outcome |
|---|---|---|
| 1 | The simulated "ordinary afterglows" grant the idea's second signature: for this star the simulated truth is a tail of the same height after every flare | **Conceded in part.** True for this star: its fitted afterglow is an equal tail alone (1,877 ppm, 5 hours; it improves the fit by 15.8 in chi-square, a tail that grows with flare energy by 1.5). The simulations therefore test only "level or fading", and 89% of the simulated passes come from stars with such a tail. **Not conceded: that such tails are a gift to chance.** Real stars have them. Of 1,190 TESS stars with a clear slow tail, 28% have the equal tail alone, 29% the growing tail alone, 43% both; one comparable star in ten has a tail as independent of flare energy as this one (93 of 913). "The same after every flare" is by itself not rare. No run with growing tails only. *Worked out* |
| 2 | "The other 12 fail the checks" proves nothing | **Conceded.** 11 of the 13 score below 6.67, and simulated stars that far out pass in 7% of cases, so "none of 12" happens 44% of the time anyway. The pairs are now: at this star's score 27% and 3.5%; above the first pass mark 59% and 6%; at any score 10%. The paper's summary had paired 27% with 10%; corrected to 3.5%. *Worked out* |
| 3 | "Two end next to half a turn" overstates | **Conceded.** Both end at 10.5 h, the last end tried, 1.4 and 1.5 h after half a turn. "Decides no star" holds at the pass marks in use |
| 4 | The hold belongs to the collector, the crossing to the observer | **Conceded.** In 7.5 hours we would see 31%, 6.7% and 0.8% of a ring pass at 2.2, 6.1 and 24 million km, all of it turned. The limits in shares of swarms: 0.38% of stars as we see them is 3% of stars with a belt at 2.2 million km and 32% at 24 million km. *Worked out* |
| 5 | Why only the biggest flares: the star's magnetic field holds back the gas of the smaller ones | **Accepted as a reading.** Source opened: in simulations a field of 75 G confines ejected gas up to about 3 × 10^32 erg of motion energy, which flares above 6 × 10^32 erg in total can exceed (*Known*). This star's smallest stacked flare gives 1.3 × 10^33 erg in the TESS band alone (*Worked out*). That the two belong together is a *Guess* |

### 5.3 Round 3 (20:39 to 20:51)

| # | The advocate's point | Outcome |
|---|---|---|
| 1 | "Common" is not "the same": the tails the fit calls equal still grow a little with flare size | **Conceded.** In the 243 stars where the fit picks the equal tail alone, the light at 2 to 6 h is higher after the bigger half of the flares in 61% of cases, by a factor of 1.3 for halves 2.8 apart in energy (about energy to the power 0.3). The fit only knows powers 0 and 1. The advocate's own two other tests failed (not an artefact of the stacking; not confined to the first hours). Both sides now agree: a tail as flat as this star's is found in about one comparable star in ten, so "the same after every flare" is a filter of about ten, not a mark. The paper no longer calls it "the sharper test". *Worked out* |
| 2 | The paper's own thin sheet stops the slow protons | **Conceded.** "A turn does not reduce the dose" holds for particles that go through. The gas of the cloud itself (protons of about 5 keV at 1,000 km/s) stops in the sheet, and what stops lands in proportion to the area shown. Whether that harms a bare sheet is not estimated. *Worked out* for the 5 keV; no source opened for how deep protons go, so no depth is quoted |
| 3 | Three big flares the search never used did not "fall back" | **Conceded at the time, as weak support for a step against a fade; withdrawn in round 4.** They picked neither the star nor the end. They show 2,840 ± 900 ppm (test 03); the fitted fade predicts 980, the step 1,650: 2.1 and 1.3 sigma below what is seen. Three flares decide little. The flares themselves were not measured again (that needs the light curves, 80 MB). *Worked out* |
| 4 | The headline limit picks the best step length | **Conceded.** At 0.2% the TESS limit is 0.38% for 3 h but 0.46 to 0.70% for 4 to 10 h, 0.58% for 2.5 h, 3.4% for 2 h, and nothing for 1.5 h. Kepler at 0.1%: 0.24 to 0.45% for 4 to 10 h, 0.68% for 3 h. Abstract and conclusions now give the range. *Worked out* |

The advocate also checked TIC 420113351 and KIC 6290811 and had no objection: both fade steadily.

### 5.4 Round 4 (20:52 to 21:03)

Asked to say also where the paper now leans too far toward the idea, the advocate named four places.

| # | The advocate's point | Outcome |
|---|---|---|
| 1a | The 3.5% is a floor | **Conceded.** The real search holds 2 stars that far above their own simulated afterglows at scores of 6.67 and more, the simulations 0.4. The paper's summary now says so |
| 1b | "Ends do not gather at half a turn" is too flat for 38 against 30 ± 5 | **Conceded.** Now "gather there weakly at most" |
| 1c | The three unused flares decide nothing after all | **Conceded; my round-3 concession withdrawn.** The measure includes the first hours, where each flare's own fade rules and grows with its size. Test 03 had already said it: "It says nothing about reflex or afterglow". I had not set the round-3 claim against that note |
| 1d | "A fake 8-hour step is never found in this star" is the half-turn rule, not noise | **Conceded.** The rule is now named |
| 2 | Write the future test now | **Accepted.** The final search can never flag this star, whatever the number of flares, because it rejects an end at half a turn. The fair test: new flares only, star and end fixed now. For each new big flare standing alone (71 s or more): light at 3 to 7.5 h minus light at 7.5 to 12 h. A step predicts 1,340 ppm, the fitted fade 560; one flare is good to 1,560. Two sigma between them: 16 new flares, 8 calendar years of TESS at its past share of time on this star (33%); three sigma: 36 flares, 19 years. Sooner: one spectrum gives the star's rotation speed along our line of sight, 35 km/s if we see it equator-on, which a belt in its equatorial plane needs. *Worked out* |
| 3 | The infrared comparison depends on the reference | **Conceded; this one counts against the idea.** At 12 micrometres the star is 3% above its kind when measured against 3.4 micrometres and 3% below when measured against the K band (test 10). A swarm equally thick in all directions is ruled out more firmly than the paper said, near 300 K and, against K, near 600 K too. A hold timed by the turn needs panels beyond 11 million km, cooler than about 440 K, so it needs a belt. *Worked out* |

No objection from the advocate to the score, to the "1 search in 20" rule or to the temperature cut.

### 5.5 Round 5, the advocate's closing (21:04 to 21:12)

| # | The advocate's point | Outcome |
|---|---|---|
| 1 | Against the idea: the level shape of the average is not rare | **Accepted.** The paper's comparison of a step with a fade, run on all 1,624 testable TESS stars: 12 prefer a step as strongly as this star does, and this star is the weakest of the 12. In nine of the other eleven the single flares differ from each other beyond the noise; the two that fit one height end at 10.5 and 11.0 h, the edge of the range. What sets this star apart is that its flares are equal, more than the shape of their average. *Worked out* |

The advocate's closing statement, shortened:

- **Strengthens the idea's standing:** what was held against the star decides nothing (fragility, the weaker
  early half, the final pass mark, the signs of a swing); its 14 flares hold one level with no trend in
  energy, and every natural source turning with the star that could be tested passes in under 2% of tries;
  the limits now say what they limit.
- **Weakens it:** equal height is ordinary (one comparable star in ten); the level shape is in 12 real
  stacks, the 3.5% is a floor, the flares outside the stack decide nothing; the idea's readings of the half
  turn, of the energy threshold and of the belt all came after the fact, and a fair test needs 36 new flares,
  19 calendar years.
- **The check that would move the question most:** the saved records are used up. Next: the 14 flares in the
  simpler brightness measurement (simple aperture photometry) with the position of the light on the detector,
  which needs the light curves again; then one spectrum.
- **Its verdict in one sentence:** "TIC 176980970 shows a real excess of about 0.13% that holds one level
  from 3 to 7.5 h after each of its 14 largest flares and ends within ten minutes of half a rotation; chance
  reaches it in 3.5% to 27% of searches, no natural source we could test gives the common end, the search
  could neither flag nor refute a plateau of this size, and nothing in the data requires a swarm."

### 5.6 The count

| Round | Points | Conceded | In part | Refused |
|---|---|---|---|---|
| 1 | 8 | 4 | 3 | 1 (dropping the half-turn rule) |
| 2 | 5 | 3 | 2 | 0 |
| 3 | 4 | 4 | 0 | 0 |
| 4 | 6 | 6 | 0 | 0 |
| 5 | 1 | 1 | 0 | 0 |
| All | 24 | 18 | 5 | 1 |

Seven of the 24 went against the idea or against my own concessions: equal tails are ordinary (round 2, my
counter), "common" is not "the same" (3), the 3.5% is a floor (4), ends gather weakly (4), the three unused
flares decide nothing (4), the infrared reference (4), the level shape in 12 stacks (5).

## 6. What it rules out, and what it cannot

- **Ruled out: that the points held against TIC 176980970 decide the case.** Fragility, the final pass mark,
  the "three weak signs" and the half-turn rule do not separate a real step from a lucky one.
- **Ruled out: that "the same height after every flare" marks a swarm.** One comparable star in ten has a
  tail that flat. It is a filter of about ten.
- **Ruled out: KIC 6219880 as "explained".** It is not a step of one length; a hold that lasts longer after
  bigger flares is not excluded.
- **Not ruled out, in either direction: what TIC 176980970 is.** The search could neither flag nor refute a
  step of its size. Luck reaches it in 3.5% to 27% of searches, and the lower number is a floor.
- **Nothing here is evidence for a swarm.** The readings that fit the idea (a hold timed by the turn, a
  threshold set by the star's magnetic field, a belt) were all thought of after seeing the data. *Guess.*
- The result of the search stands: no star passes.

## 7. Open points

- **The next check with new data** (needs the owner's word, it is a download of about 80 MB): the 14 flares
  in simple aperture photometry, with the position of the light on the detector. It can end the case for
  every reading at once if the extra light is not on the star or is made by the processing.
- One spectrum of the star: 35 km/s along our line of sight if we see it equator-on.
- New flares only, star and end fixed: 16 for two sigma, 36 for three (8 and 19 calendar years of TESS at its
  past share of time on this star). Whether ESA's PLATO mission will watch the star was not checked.
- TIC 404012623: a second look.
- Whether to run the search again without the half-turn rule (1.5 hours of machine time; no star's verdict
  would change).
- The page shows none of this. Changing it needs the owner's word.

## 8. How to reproduce

    cd flarestack
    for f in population own_odds vet_five kic_height hours tails band_and_orbits three_flares limits_by_duration new_flares_test shape_all; do .venv/bin/python extra/advocate/$f.py; done

## 9. Corrections and changes

- **28 Nov, 21:15.** Rounds 2 to 5 added; closed.
- **28 Nov.** First written, after round 1.

## 10. Sources

- Alvarado-Gómez and others 2018, "Suppression of Coronal Mass Ejections in active stars by an overlying
  large-scale magnetic field: a numerical study", abstract: https://arxiv.org/abs/1806.02828 (opened
  28 November 2026).
