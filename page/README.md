# The public page

`spotting-a-dyson-swarm.html` is the source of the page published at
https://claude.ai/artifact/WCfzHLkXSgUPzEsEWFVNb1 (shared as "anyone with the link").

It is one self-contained file: text, styles, animations and charts. The publishing step wraps it in a
document skeleton, so the file itself starts at `<title>`.

## Structure, set by the project owner

The order below was asked for on 28 November 2026 (page version 65): each idea together with what its test
found, and everything else last.

0. The top (asked for on 20 November 2026): the title and what the project is, with the animation beside it on
   the first screen and the results top-down: the two stars that came close, each with its luck figure (how
   often ordinary flares alone do as well: in 27 and in 78 of 100 simulated searches, test 12 of idea 1), then
   what stood out along the way, then the stars read and searched. Then one section, "What we did, and what
   came out": the steps from stars read to the two that came close, whose data, how much and how long, and
   the reading help. Keep these numbers in step with the findings of each idea.
1. The four ideas, each followed at once by what its test found. The idea's own chapter (`#flare`,
   `#corridor`, `#cutoff`, `#radio`) runs in the order asked for on 20 November 2026: a short description,
   then the animations and charts, so that a reader sees the idea before any questioning of it; then what
   nature does and what would kill it; then three questions, each with our number and a box of reasons for
   and against: is it really new, does the physics hold up, would builders really do it. The long form of the
   three is in each idea's README. The findings follow as the second part of the same chapter (`#tests`,
   `#tests-2`, `#tests-3`, `#tests-4`, class `found`, no rule between the two parts), **high level only**.
   The detail lives in [`notes/`](../notes/README.md).
   For idea 1 the findings open with the two stars that came close (`#standing`). Each star has all of its
   data in one place: the drawing to scale with the swarm sizes, and its measurements joined right under it
   (`.star`). Then how the search was run, then the other six stars that stood out.
2. Last: the ideas that were ruled out, then what we assume, where the work is, what the page is, and the
   sources.

Wording (asked for on 28 November 2026): no star is called a candidate, and the word is not used anywhere on
the page. A star that came close stays on the page with its animation as a "what if", with its luck figure
next to it. Nothing is called a detection.

Every number in the findings must be traceable to a test note.

For a star that came close, say which signs of the idea were never tested, which data exist, and
what would be needed and from whom (asked for on 19 November 2026; see idea 1, test 10).

## Checking before publishing

    python3 page/preview.py && node --check page/_page.js

Then open `page/_preview.html` (see the top of `preview.py` for the URL parameters) at desktop and phone
width, in the light and the dark theme. With Chrome installed, a screenshot of one section:

    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
      --window-size=1200,4000 --virtual-time-budget=4000 --screenshot=tests.png "file://$PWD/page/_preview.html?only=tests"

`only=flare,tests` shows an idea together with its findings.

## Publishing

The page is published as a Claude artifact from this file, to the same address each time. Version 17 is the
first one published from this folder.
