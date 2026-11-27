#!/bin/sh
# run_search5.sh: judge every patch with search5.py and run the fake cliffs. Machine only, about 8 minutes.
#   needs: search3 scan and search4 events for every patch (run_patch.sh and run_search4.sh did that)
cd "$(dirname "$0")" || exit 1
PY=../flarestack/.venv/bin/python
PATCHES="kepler north mid cap2 cap3 cap4 cap5"
$PY -I extra/gaia_extra.py $PATCHES > gaia_extra.out 2>&1 || exit 1
$PY -I extra/search5.py judge $PATCHES 2>&1 | grep -v -E "RuntimeWarning|ret = ret|var = nanvar|slice" > search5.txt || exit 1
for n in $PATCHES; do
  $PY -I extra/fake_cliffs5.py "$n" 2>&1 | grep -v -E "RuntimeWarning|ret = ret" > "fake_cliffs5_$n.txt"
done
$PY -I extra/fake_cliffs5.py hot $PATCHES 2>&1 | grep -v -E "RuntimeWarning|ret = ret" > fake_cliffs5_hot.txt
echo "$(date '+%Y-%m-%d %H:%M:%S')  search5 and its fake cliffs done"
