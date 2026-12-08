# swarmspotting

How would a half-built Dyson swarm give itself away, and can public telescope data show it?

A Dyson swarm is a huge cloud of sun-catching panels placed around a star to collect its energy. This project
started as a thought experiment: 61 ideas for spotting one, each attacked with rough numbers and a search for
earlier papers. Four survived. This repository holds the tests of those four on real data.

**Nothing here is evidence that anyone is building anything around any star.**

## Where things are

| Path | What |
|---|---|
| [`notes/`](notes/README.md) | The lab notes: one folder per idea, one file per test, plus a dated journal |
| [`flarestack/`](flarestack/README.md) | The tool for idea 1: downloads light curves, finds flares, searches for a step after them |
| `corridor/` | The tool for idea 2: fits the lane's shape around every transit of a planet |
| `cutoff/` | The tool for idea 3: reads SPHEREx images, measures every star on them, searches the spectra for a cliff |
| [`page/`](page/README.md) | Source of the public page that explains the four ideas with animations |
| [`paper/`](paper/README.md) | The paper on idea 1, "The Flare Reflex" |

The public page: https://claude.ai/artifact/WCfzHLkXSgUPzEsEWFVNb1. It stays high level; the notes hold the detail.

## The four ideas and where they stand (20 November 2026)

| Idea | What a swarm would do | Tested? | So far |
|---|---|---|---|
| 1. [Flare reflex](notes/idea-1-flare-reflex/README.md) | Panels turn edge-on after a dangerous flare, so the star looks a fixed amount brighter for a few hours | 2,678 TESS stars and 2,236 Kepler stars searched (tests 01 to 10) | No confirmed step. Eight stars were flagged: four explained, two fell away with more data, two still open. The third sign, the heat glow, is untested (test 10). |
| 2. [Sunlit corridor](notes/idea-2-sunlit-corridor/README.md) | A clear lane kept open toward the home planet makes the star brighter exactly during the planet's transit | 2,025 Kepler planets (tests 01 to 03) | No lane. Three planets were flagged and all three are explained. |
| 3. [Colour cutoff](notes/idea-3-colour-cutoff/README.md) | Panels let through the light they cannot use, so the star dims in visible light but not in infrared, with a sharp cliff | 436,483 stars in seven patches of sky, with SPHEREx (tests 01 to 08) | No cliff. Eight stars scored above a bar and all eight are explained. 83 stars that changed in one detector alone are explained as a group: stars that vary, and crowded stars. On 20 November a fault of the search was found and repaired: one of its rules threw out stars with deep cliffs, so what we had said about cliffs hiding 15% and more was too good (test 08). Blind from 1.04 to 1.15 micrometres, where silicon's cutoff sits. |
| 4. [Radio glow](notes/idea-4-radio-glow/README.md) | Conducting panels inside the star's magnetic field make a radio glow that never switches off | No | The data need a request to the LOFAR team; nothing has been sent. |

In numbers (20 November 2026): data of about 730,000 stars read (1.4 terabytes, in one week, on one laptop);
about 440,000 of them searched in full; 63 stood out in a search; 44 of those failed the searches' own checks and
19 were looked at by hand; 15 have ordinary causes and 2 fell away with more data; 2 flare stars of idea 1 are
still standing, neither explained nor confirmed. How each number is counted is in the journal entry of 20
November (12:58). What would settle the two stars is on the page and in
[test 10 of idea 1](notes/idea-1-flare-reflex/test-10-infrared-records.md).

## How the work is done

- Everything runs on one laptop. Data come from public archives and are streamed, used and deleted. No cloud
  jobs and no AI calls inside the pipelines.
- Before a long run: expected time, download size and cost are written down first.
- Every claim is labelled *Known* (with a source that was opened), *Worked out* (our own rough number) or
  *Guess*.
- A flagged star is a star to look at, not a detection.
- Mistakes are corrected in the open: each note keeps a dated line saying what was wrong and what replaced it.

## Quick start for the flare tool

    cd flarestack
    uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python numpy scipy astropy matplotlib
    .venv/bin/python flarestack.py star --mission kepler --id 9726699 --plot     # one star
    .venv/bin/python afterglow.py out_v2 --show 176980970                        # one flagged star, from saved curves
    .venv/bin/python vet.py out_v2 --id 176980970                                # second look, downloads the star again

The repository keeps the two result tables (`flarestack/out_v2/summary.csv` and `stage2.csv`) and the files of
the flagged stars. The other per-star result files (about 240 MB) are left out; the commands in the test notes
rebuild them.

## About this copy

The work has been done since 13 November 2026 in a private repository. This public repository is a copy of its
files as of 8 December 2026, without the commit history. The project's dated journal is kept privately, and so
are first drafts of papers on the other three ideas, which have not been reviewed.

## Licence

The code (`flarestack/`, `corridor/`, `cutoff/` and the scripts of the page) is under the MIT licence; see
`LICENSE`. The notes, the page text, the paper, the article and the reports are under
[Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/): reuse them freely, with credit.
The telescope data are not ours; they belong to their archives and are public.
