# Paper on idea 1

"The Flare Reflex: A Signature of Megastructures That React to Their Star". The owner chose this title on
the night of 28 November 2026, so that the idea leads and not the telescopes; until then it was "A search for
constant post-flare brightening in TESS and Kepler flare stars: a test for megastructures that react to
flares". Written and reviewed on 28 November 2026. Status: revised draft, not submitted anywhere. What
the three reviews raised and what was done is in `review-notes.md`. The paper reports the final search (run with
`FLARESTACK_REPAIR=1`, tables `stage2_repaired.csv`), which flags no star, and the first version and its four
stars as one section.

Length: 21 pages, about 12,000 words of main text (11,650 by the count used on 4 December, and about 170 added late
that night when the turn became an example, 119 on the afternoon of 7 December: Davenport's limb idea credited and a
limitation on decay shapes, and about 65 that night: Pietras et al. 2022 cited in sections 2.3 and 9.3, and about 60 on 8 December: what the profiles of Pietras et al. give for TIC 176980970 and why that is a weak test; 12,000 before the reading
pass of that night, 10,650 before the infrared section went in), abstract 222 words since 7 December, when it got the motive, protection, and the end of the excess in hours (the journal asks for one paragraph of not more than 250). On the evening of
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
| `aastex631.cls` | the journal's class file, version 6.3.1 (LaTeX Project Public License). Kept here and in the package for arXiv because TeX Live ships only version 7 of the class since 4 August 2025 |
| `paper.pdf` | the typeset paper (built with Tectonic; arXiv's own build differs in some line breaks, see "Before posting") |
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

To compile the way arXiv does (pdfLaTeX in TeX Live 2025 as it stood on 3 August 2025, which arXiv's help page
gives for its default), unpack the package for arXiv into an empty folder and run, with Docker started:

    D=$(mktemp -d) && tar -xzf arxiv-submission.tar.gz -C "$D"
    docker run --rm --network none --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$D":/work -w /work \
        registry.gitlab.com/islandoftex/images/texlive:TL2025-2025-08-03-full \
        sh -c 'for i in 1 2 3; do pdflatex -interaction=nonstopmode -halt-on-error paper.tex > run$i.console 2>&1; done; tail -n 2 run3.console'

(The image is 5.3 GB. Do not send pdfLaTeX's console output to `paper.out`: hyperref reads that file.) A current
pdfLaTeX (TeX Live 2026, the basic scheme and the packages this paper loads, 0.3 GB) is in `~/texlive-paper-test`;
its programs are in `~/texlive-paper-test/bin/universal-darwin` and are not on the PATH.

The per-star result files that the figures and the simulations read (`flarestack/out_v3`, `flarestack/out_kepler`)
are not in the repository except for the stars named in the paper; `flarestack/README.md` says how to make them
again from the public archive.

## Before posting

- Optional: archive this repository together with the per-star stacks (0.55 GB) at Zenodo and put the DOI in
  "Data and code availability".
- Compiled the way arXiv compiles on 4 December 2026, on 7 December at 16:18, 22:09, 22:17 and 22:27, and on 8 December at 09:25, after the last change to the text: the
  package below, unpacked into an empty folder, with pdfLaTeX in TeX Live 2025 as of 3 August 2025, four passes:
  21 pages, no error, no unresolved reference, every font embedded. It also compiles with pdfLaTeX of TeX Live
  2026 and with Tectonic. arXiv's TeX Live 2023, which an author may choose instead, was not tried. In arXiv's
  form keep the processor `pdflatex` and TeX Live 2025, and still look at the PDF arXiv shows before the
  submission is final.
- What that test found. (1) The first attempt failed: with the `array` package of that TeX Live, AASTeX 6.3.1
  stops with "Extra \or" at any table that has `p{}` columns (arXiv's help page lists a clash between this class
  and `array`; rolling `array` back does not help). Table 5 was the only such table. Its rows are now written with
  `\checkrow`, two boxes of the same widths, and the table looks as before. Do not use `p{}`, `m{}` or `b{}`
  columns with this class. (2) arXiv's PDF differs from `paper.pdf` in some line breaks: Tectonic sets the text in
  Latin Modern, pdfLaTeX in Computer Modern. The words are the same, and with the measured rule for headings
  (next point) both builds break their pages at the same places. (3) The five footnotes reach 4 mm into the
  margin in every build; a bare test file with this class does the same, so it is the class and was left.
- Headings: `\roomfor{N}` starts a new column before a heading when fewer than N lines are left in the column
  (9 for a section, 6 for a subsection). Since 23:28 on 4 December it measures the room, as the needspace
  package does. Before, it used stretchable glue and a penalty; that left gaps of up to 17 lines and broke
  differently in the two builds. Now no column ends more than 5 lines early before a heading and every heading
  has at least 5 lines below it, in both builds.
- The files for arXiv are packed in `paper/arxiv-submission.tar.gz` (not in the repository; made on 8 December
  at 09:25 from `paper.tex`, `paper.bbl`, `numbers_luck.tex`, `aastex631.cls` and the seven figures). Pack again
  after any change, and compile the package as described under "Rebuild".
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

Upload `arxiv-submission.tar.gz` (it holds `paper.tex`, `paper.bbl`, `numbers_luck.tex`, `aastex631.cls` and
`figures/*.pdf`). Processor `pdflatex`, TeX Live 2025. Primary class astro-ph.SR, cross-list
astro-ph.IM. A first submission in astro-ph needs an endorser.
