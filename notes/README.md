# Notes

The public page stays high level. Everything behind it lives here: one folder per idea, one file per test,
every test note with the same sections in the same order.

## Layout

    notes/
      README.md                 this file
      _template-test.md         copy this to start a new test note
      data-and-observing.md     how much data exists, what more could be used, and whether to observe ourselves
      questions.md              questions from the project owner that are not tests, with their answers
      idea-1-flare-reflex/
        README.md               the idea, what it predicts, what would kill it, list of tests, where it stands
        test-01-gj1243-pilot.md
        test-02-tess-3169-stars.md
        test-03-three-flagged-stars.md
        test-04-tess-10341-stars.md
        test-05-kepler-3420-stars.md
        test-06-fresh-sectors.md
        test-07-tess-second-catalogue.md
        test-08-tess-with-full-frame-sectors.md
        test-09-tess-third-catalogue.md
        test-10-infrared-records.md
        test-11-half-turn-check.md
      idea-2-sunlit-corridor/
        README.md
        test-01-kepler-695-planets.md
        test-02-kepler-1171-planets.md
        test-03-kepler-cool-stars-short-orbits.md
      idea-3-colour-cutoff/
        README.md
        test-01-spherex-pilot-45-stars.md
        test-02-kepler-field.md
        test-03-four-patches-away-from-the-milky-way.md
        test-04-three-rules-seven-patches.md
        test-05-hot-stars-and-gaia-variables.md
        test-06-stars-that-changed-in-one-detector.md
        test-07-second-look-as-rules.md
        test-08-the-scatter-rule-and-deep-cliffs.md
      idea-4-radio-glow/README.md

A test gets the next free number inside its idea's folder: `test-NN-short-name.md`. Follow-up work on stars
that a test flagged is its own test note, because it has its own question.

## Index

Across ideas: [how much data is there, and could we observe ourselves?](data-and-observing.md) ·
[questions that are not tests](questions.md): does orbital speed make dodging a flare pointless; would a swarm
grind itself down, and what design avoids it

| Idea | Note | Status | One line |
|---|---|---|---|
| 1 Flare reflex | [idea](idea-1-flare-reflex/README.md) | tested on two telescopes | No confirmed step. Three stars are open: two from TESS, one from Kepler at the threshold. |
| | [test 01: GJ 1243 pilot](idea-1-flare-reflex/test-01-gj1243-pilot.md) | done | Ordinary afterglow, no step. |
| | [test 02: 3,169 TESS stars](idea-1-flare-reflex/test-02-tess-3169-stars.md) | done | Afterglows everywhere; 2 stars pass all checks, 1 close call. |
| | [test 03: the three flagged stars](idea-1-flare-reflex/test-03-three-flagged-stars.md) | done, open | Second look settles nothing; reasons to doubt a swarm; what would settle it. |
| | [test 04: 10,341 more TESS stars](idea-1-flare-reflex/test-04-tess-10341-stars.md) | done | 448 more testable stars, no new flagged star. The TESS catalogue is used up. |
| | [test 05: 3,420 Kepler flare stars](idea-1-flare-reflex/test-05-kepler-3420-stars.md) | done, open | No confirmed step. With hot stars left out, 2 stars pass the checks: 1 afterglow, 1 at the threshold. |
| | [test 06: fresh sectors for the flagged stars](idea-1-flare-reflex/test-06-fresh-sectors.md) | done | With fresh sectors in the full search, TIC 270491761 no longer passes every check; TIC 159510452 falls well below the threshold; TIC 176980970 has no usable fresh data. |
| | [test 07: TESS flare stars from a second catalogue](idea-1-flare-reflex/test-07-tess-second-catalogue.md) | done | 6,556 more stars, no new flagged star. A check for false flares took a fifth of the TESS stars out; 2,664 are searched now, 1,843 testable. |
| | [test 08: TESS stars with their unused full-frame sectors](idea-1-flare-reflex/test-08-tess-with-full-frame-sectors.md) | done | 901 stars got 3,836 more sectors. Scores from a dozen flares turned out unstable: one flagged star fell, a new one rose. |
| | [test 09: TESS flare stars from a third catalogue](idea-1-flare-reflex/test-09-tess-third-catalogue.md) | done, open | Third catalogue added 42 searchable stars. Search over all TESS stars with all data: 2,678 stars, 1,999 testable, two pass every check (TIC 176980970; TIC 420113351, which leans natural). |
| | [test 10: the heat glow, what infrared records exist](idea-1-flare-reflex/test-10-infrared-records.md) | done, open | The third sign of idea 1 is untested and cannot be tested with the records that exist: 2 of 280 big flares of the eight flagged stars have one infrared exposure in the 8 hours after the peak, and one exposure is several times too coarse. The steady 12-micrometre brightness of TIC 176980970 is ordinary. What could test it: JWST Added on 23 November: what the infrared would show through a flare, and what would improve each open case; the flare itself measured for the charts (5.12). |
| | [test 11: is the end of the extra light tied to the star's turn?](idea-1-flare-reflex/test-11-half-turn-check.md) | done, open | For TIC 176980970: the turn of 14.7 hours is certain, but the extra light does not behave like a bright patch that turns out of sight; the half-turn match looks like a coincidence. Whether light comes back one turn later is not settled. |
| 2 Sunlit corridor | [idea](idea-2-sunlit-corridor/README.md) | tested on Kepler | 2,025 planets in three runs. No lane. |
| | [test 01: 695 Kepler planets on long orbits](idea-2-sunlit-corridor/test-01-kepler-695-planets.md) | done | No bump passes the checks. Three scored above chance: a fault of our tool, a glitch, an instrument drift. |
| | [test 02: 1,171 Kepler planets on orbits of 20 to 100 days](idea-2-sunlit-corridor/test-02-kepler-1171-planets.md) | done | None above chance, and no lean in all of them together. |
| | [test 03: 159 planets of cool stars on short orbits](idea-2-sunlit-corridor/test-03-kepler-cool-stars-short-orbits.md) | done | None above chance. All 610 Kepler planets that get 0.2 to 5 times Earth's light are tested. |
| 3 Colour cutoff | [idea](idea-3-colour-cutoff/README.md) | tested on seven patches of sky | 436,483 stars: no cliff. Every star that scored above a bar so far (eight) is explained. A fault of the search was found and repaired on 20 November (test 08). Blind at silicon's own cutoff for now. |
| | [test 01: a pilot on 45 stars with SPHEREx](idea-3-colour-cutoff/test-01-spherex-pilot-45-stars.md) | done | The method works; about 17 million stars are in reach. |
| | [test 02: every star in reach in the Kepler field](idea-3-colour-cutoff/test-02-kepler-field.md) | done, second looks open | None clears the bar. A sharp cliff hiding 20% of the light would have been found in 95 to 99% of the stars. 51 stars changed in the bluer detector alone. |
| | [test 03: four patches away from the Milky Way](idea-3-colour-cutoff/test-03-four-patches-away-from-the-milky-way.md) | done | 172,546 more stars. Five score above the Kepler field's bars; none is a cliff: three eclipsing pairs of stars, one star at the brightness limit, one ordinary hot star. |
| | [test 04: three more rules, seven patches judged again](idea-3-colour-cutoff/test-04-three-rules-seven-patches.md) | done | No star above the bar in the six patches away from the Milky Way; highest scores 4.1 to 6.1. Star F is a hot star of low gravity; the highest bar is held by a hot star behind dust. A cliff hiding 20% would have been found in 90 to 100% of stars. |
| | [test 05: hot stars by Gaia's class and gravity, stars that Gaia saw change](idea-3-colour-cutoff/test-05-hot-stars-and-gaia-variables.md) | done | 434,176 stars judged, no cliff. The bar near 0.9 micrometres falls from 9.1 to 5.4; a cliff hiding 15% of a hot star's light at 0.86 micrometres would now be found in 87% of them (0% before). Two stars above the new bars (G and H): in both the cliff comes from the fit and is not in the images next to the cutoff |
| | [test 06: the 83 stars that changed in one detector alone](idea-3-colour-cutoff/test-06-stars-that-changed-in-one-detector.md) | done | None is confined to the short wavelengths: the longer wavelengths, taken in the same exposures, changed too (0.44 of the short-wavelength change). Two ordinary causes: stars that vary, and crowded stars whose neighbours' light moves in and out of the measuring box. 2 not settled one by one |
| | [test 07: the checks of the second look as rules](idea-3-colour-cutoff/test-07-second-look-as-rules.md) | done | A score of 4 or more must show in the images next to its cutoff and in the star's core: 28 of 690 fall away, star G among them. Bars 5.4, 5.4, 6.1, 6.9; star H stays above and explained by hand. Three forms of the rule in one night, each change forced by the fake cliffs |
| | [test 08: the scatter rule kept deep cliffs out; rule 9](idea-3-colour-cutoff/test-08-the-scatter-rule-and-deep-cliffs.md) | done | A fault of the search, found and repaired. As it stood, the search found a cliff hiding 20% in 28 to 47% of stars, not in 96 to 100% as printed. With rule 9: 91 to 100% for 20 to 50%. 2,307 more stars judged, none above a bar. |
| 4 Radio glow | [idea](idea-4-radio-glow/README.md) | not tested | The data need an account or a request to the LOFAR team. |

## Rules for a test note

1. **Three labels.** *Known* means measured or published by others, with a link that was opened in this
   project. *Worked out* means our own rough number; trust it to within a factor of a few unless the note says
   otherwise. *Guess* means a judgement that could easily be wrong.
2. **Predictions first.** Before a result is called "explained" or "ruled out", write down what each reading
   predicts for that test. If the readings predict the same thing, the test settles nothing and the note says so.
3. **A flagged star is a star to look at.** It is not a detection, and it is not explained until a test that
   could have gone the other way says so.
4. **Corrections stay visible.** When something turns out wrong, the note keeps a dated line saying what was
   wrong and what replaced it.
5. **Numbers upfront.** Before a long run the note records expected time, download size and cost, and afterwards
   what it really took.
6. **Reproducible.** Every number in a note comes from a command written in the note. One-off scripts are saved
   in the repository, not left in a temporary folder.
7. **Nothing here is evidence that swarms exist.** The notes say what was looked for, what was found and what
   the data cannot tell.
