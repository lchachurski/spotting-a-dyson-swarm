# Paper on idea 1

"The Flare Reflex: A Signature of Megastructures That React to Their Star". The owner chose this title on
the night of 28 November 2026, so that the idea leads and not the telescopes; until then it was "A search for
constant post-flare brightening in TESS and Kepler flare stars: a test for megastructures that react to
flares". Written and reviewed on 28 November 2026. Status: revised draft, not submitted anywhere. What
the three reviews raised and what was done is in `review-notes.md`. The paper reports the final search (run with
`FLARESTACK_REPAIR=1`, tables `stage2_repaired.csv`), which flags no star, and the first version and its four
stars as one section.

Length: 21 pages, about 11,650 words of main text by the count used on 4 December (12,000 before the reading
pass of that night, 10,650 before the infrared section went in), abstract 192 words (the journal asks for one paragraph of not more than 250). On the evening of
4 December 2026, on the owner's request, the paper got a section of its own on the infrared signature
(Section 7: three equations, Figure 7, and the test with WISE and NEOWISE exposures, test 15 of idea 1), one
closing section in place of three parts (Section 9, "Limits and next steps": where the measurement stops, what
would take it deeper on the same stars, the limitations of the method), a shorter account of the first version
of the search, new conclusions and a new, shorter abstract. The state before is the git tag
`paper-1-before-infrared-section` (19 pages, abstract 248 words). The reading pass followed the same night
(tag `paper-1-before-reading-pass`; `review-notes.md`, last section): what was said twice is out, 345 words,
and the paper stays at 21 pages, because the rest is content.

Until 4 December: 19 pages, about 10,250 words of main text, abstract 248 words (the journal's
limit is 250; it had 220 until the evening of 3 December, when the owner asked for the infrared test in it). On 3 December 2026, on the owner's questions, Figure 1 got a third panel (the same hours in the
mid-infrared, where a swarm that turns gives less light and a flare more) and the infrared test its place in
sections 2.2, 7.2, 7.3, 7.5 and the conclusions (`review-notes.md`, last section; `notes/questions.md`,
section 8); the paper had 18 pages until then. On 2 December 2026, on the owner's reading, the sentence "No star is flagged." left the
abstract and "equally high after every large flare" got its condition, "if the whole swarm reacted"
(`review-notes.md`, last section; `notes/questions.md`, section 7). On 1 December 2026 a part "What the search does not reach" was added on the owner's question
(section 7.5: how large a swarm passes unseen, the Fermi paradox in one sentence, PLATO and ET; see
`notes/questions.md`, section 6). The paper was shortened on the night of
28 November 2026 on the owner's question; it had been 21 pages with an abstract of exactly 250 words. That
version is kept as the git tag `paper-long-21-pages`. What was cut and where it went, and the 40 places changed when the text was read sentence by
sentence on 29 November, are the last two sections of `review-notes.md`.

| File | What it is |
|---|---|
| `paper.tex` | the text (AASTeX 6.3.1, two columns) |
| `paper.pdf` | the typeset paper |
| `refs.bib`, `paper.bbl` | the reference list; every record checked against Crossref or arXiv |
| `numbers_luck.tex` | numbers of the simulated searches and of the infrared estimate, written by `paper_numbers.py` |
| `paper_numbers.py`, `paper_numbers.txt` | every number the text quotes from the search tables, and the printout |
| `figures/make_figures.py`, `figures/*.pdf` | the seven figures |
| `infrared_stack.json`, `infrared_vs_visible.json` | the numbers of Section 7 and Figure 7, written by `flarestack/extra/infrared_flares.py` and `flarestack/extra/infrared_vs_visible.py` (test 15 of idea 1); `paper_numbers.py` prints them |
| `one_flare_noise.txt` | printout of `flarestack/extra/one_flare_noise.py`: how well one flare of TIC 176980970 is measured, what a telescope for one star would gain, and the chances quoted for timing the end flare by flare (Section 9.2) |
| `infrared_directions.txt` | printout of `flarestack/extra/infrared_directions.py`: from which directions the infrared drop of a swarm would be seen, and the net change once the star's own uncovered light is counted (sections 7.2 and 7.5) |
| `review-notes.md`, `review_checks.txt` | the review of 28 November and the printout of the checks it led to (`flarestack/extra/review_checks.py`) |
| `advocate_checks.txt` | printout of the checks made when the paper was argued from the idea's side on the evening of 28 November (`flarestack/extra/advocate/*.py`; `notes/idea-1-flare-reflex/test-14-argued-from-the-ideas-side.md`) |
| `outline.md` | the plan of the first sitting (older than the false-alarm check; the paper no longer follows it on the two stars) |

## Rebuild

    cd flarestack
    out_luck/run_repaired.sh; out_luck/run_repaired_search.sh                                    # the final search: simulated searches, then the search; 1.5 hours
    out_luck/run_tess.sh; out_luck/run_kepler.sh; out_luck/run_dumps.sh; out_luck/run_deep.sh   # simulated searches of the first version, about 2 hours
    .venv/bin/python extra/review_checks.py > ../paper/review_checks.txt                         # the checks of the review, 5 minutes
    for f in population own_odds vet_five kic_height hours tails band_and_orbits three_flares limits_by_duration new_flares_test shape_all; do
        echo "######## extra/advocate/$f.py"; .venv/bin/python extra/advocate/$f.py; done > ../paper/advocate_checks.txt   # one minute
    .venv/bin/python -I extra/infrared_flares.py > ../notes/idea-1-flare-reflex/test-15-printout.txt              # the infrared test; needs flarestack/data_ir (test 15); writes ../paper/infrared_stack.json; 2.5 minutes
    .venv/bin/python -I extra/infrared_vs_visible.py > ../notes/idea-1-flare-reflex/test-15-printout-visible.txt  # writes ../paper/infrared_vs_visible.json
    .venv/bin/python -I extra/one_flare_noise.py > ../paper/one_flare_noise.txt
    cd ../paper
    ../flarestack/.venv/bin/python paper_numbers.py > paper_numbers.txt
    (cd figures && ../../flarestack/.venv/bin/python make_figures.py)
    tectonic --keep-intermediates paper.tex            # brew install tectonic

The per-star result files that the figures and the simulations read (`flarestack/out_v3`, `flarestack/out_kepler`)
are not in the repository except for the stars named in the paper; `flarestack/README.md` says how to make them
again from the public archive.

## Before posting

- Optional: archive this repository together with the per-star stacks (0.55 GB) at Zenodo and put the DOI in
  "Data and code availability".
- Compile once with pdfLaTeX (arXiv's engine); the PDF here is built with Tectonic, and pdfLaTeX is not
  installed on this Mac (checked on 4 December). arXiv compiles the source itself and shows the result before
  the submission is final: look at that PDF.
- The files for arXiv are packed in `paper/arxiv-submission.tar.gz` (not in the repository; made on 4 December
  from `paper.tex`, `paper.bbl`, `numbers_luck.tex` and the seven figures). Pack again after any change.
- PLATO (Section 9.1): checked word for word in the mission paper's full text on 4 December (26 cameras, 24 of
  them in white light, read every 25 seconds; a minimum of two years of continuous observation per field).
  Whether TIC 176980970 is in PLATO's first field is not established (22.9 degrees from the centre of a field
  about 49 degrees across).
- "Data and code availability" no longer promises an archive of the per-star stacks: it says they are not in
  the repository, can be rebuilt with the code, and are available on request. If a Zenodo archive is made,
  put its DOI there.
- Author line: name as in the licence, "Independent researcher", no email address. Change if wanted.
- The public page is aligned with the paper as it stood on 28 November 2026; it does not yet have the infrared
  test.

## For arXiv

Upload `paper.tex`, `paper.bbl`, `numbers_luck.tex` and `figures/*.pdf`. Primary class astro-ph.SR, cross-list
astro-ph.IM. A first submission in astro-ph needs an endorser.
