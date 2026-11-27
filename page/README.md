# The public page

`spotting-a-dyson-swarm.html` is the source of the page published at
https://claude.ai/artifact/WCfzHLkXSgUPzEsEWFVNb1 (shared as "anyone with the link").

It is one self-contained file: text, styles, animations and charts. The publishing step wraps it in a
document skeleton, so the file itself starts at `<title>`.

## Structure, set by the project owner

0. The top (asked for on 20 November 2026): the title and what the project is, with the animation beside it on
   the first screen and the results top-down (still standing, looked at by hand, thrown out by the checks,
   stars read and searched). Then one section, "What we did, and what came out": the steps from stars read to
   stars standing, whose data, how much and how long, the stars still standing with what would settle each,
   and the reading help. The repository leads the footer; mentions in the text link there. Keep these
   numbers in step with the test sections.
1. The four ideas. No test results here. Each chapter runs in this order (asked for on 20 November 2026): a
   short description, then the animations and charts, so that a reader sees the idea before any questioning
   of it; then what nature does and what would kill it; and as the very last block three questions, each with
   our number and a box of reasons for and against: is it really new, does the physics hold up, would
   builders really do it. The long form of the three is in each idea's README.
2. The ideas that were ruled out.
3. Tests, at the bottom, **high level only**. The detail lives in [`notes/`](../notes/README.md).

Every number in the Tests section must be traceable to a test note.

For a flagged star that is still open, say which signs of the idea were never tested, which data exist, and
what would be needed and from whom (asked for on 19 November 2026; see idea 1, test 10).

## Checking before publishing

    python3 page/preview.py && node --check page/_page.js

Then open `page/_preview.html` (see the top of `preview.py` for the URL parameters) at desktop and phone
width, in the light and the dark theme. With Chrome installed, a screenshot of one section:

    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --hide-scrollbars \
      --window-size=1200,4000 --virtual-time-budget=4000 --screenshot=tests.png "file://$PWD/page/_preview.html?only=tests"

## Publishing

The page is published as a Claude artifact from this file, to the same address each time. Version 17 is the
first one published from this folder.
