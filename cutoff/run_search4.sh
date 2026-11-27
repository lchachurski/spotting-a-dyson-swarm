#!/bin/sh
# run_search4.sh: judge every patch again with the rules of extra/search4.py, then the fake-cliff test per patch.
# Machine only. Needs `extra/search3.py NAME scan` done for every patch (run_patch.sh does that).
# Printouts: search4_events.txt, search4.txt (all patches, the first one sets the bars), fake_cliffs4_NAME.txt,
# fake_cliffs4_hot.txt (every hot star of all patches).
cd "$(dirname "$0")" || exit 1
PY=../flarestack/.venv/bin/python
PATCHES="kepler north mid cap2 cap3 cap4 cap5"
$PY extra/search4.py events $PATCHES > search4_events.txt 2>&1 || exit 1
$PY extra/search4.py judge $PATCHES > search4.txt 2>&1 || exit 1
for n in $PATCHES; do
  $PY extra/fake_cliffs4.py "$n" 2>&1 | grep -v -E "RuntimeWarning|ret = ret" > "fake_cliffs4_$n.txt"
done
$PY extra/fake_cliffs4.py hot $PATCHES 2>&1 | grep -v -E "RuntimeWarning|ret = ret" > fake_cliffs4_hot.txt
echo "$(date '+%Y-%m-%d %H:%M:%S')  all patches judged again, fake cliffs done" >> search4_events.txt
