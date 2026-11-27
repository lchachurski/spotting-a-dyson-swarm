#!/bin/sh
# run_search6.sh: judge every patch with search6.py and run the fake cliffs. Machine only, about 8 minutes.
#   needs everything run_search5.sh made (Gaia tables, search3 scans, search4 events)
cd "$(dirname "$0")" || exit 1
PY=../flarestack/.venv/bin/python
PATCHES="kepler north mid cap2 cap3 cap4 cap5"
$PY -I extra/search6.py judge $PATCHES 2>&1 | grep -v -E "RuntimeWarning|ret = ret|var = nanvar|slice" > search6_all.txt || exit 1
sed -n '/search6: scores of 4 and more/,$p' search6_all.txt > search6.txt
for n in $PATCHES; do
  $PY -I extra/fake_cliffs6.py "$n" 2>&1 | grep -v -E "RuntimeWarning|ret = ret" > "fake_cliffs6_$n.txt"
done
$PY -I extra/fake_cliffs6.py hot $PATCHES 2>&1 | grep -v -E "RuntimeWarning|ret = ret" > fake_cliffs6_hot.txt
echo "$(date '+%Y-%m-%d %H:%M:%S')  search6 and its fake cliffs done"
