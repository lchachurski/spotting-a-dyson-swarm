#!/bin/sh
# run_search7.sh: the stars the scatter rule kept out (search7.py), and fake cliffs put through every rule. Machine only, about 9 minutes.
#   needs everything run_search6.sh made
cd "$(dirname "$0")" || exit 1
PY=../flarestack/.venv/bin/python
PATCHES="kepler north mid cap2 cap3 cap4 cap5"
$PY -I extra/search7.py scan $PATCHES 2>&1 | grep -v -E "RuntimeWarning|ret = ret|var = nanvar|slice" > search7_scan.txt || exit 1
$PY -I extra/search7.py judge $PATCHES 2>&1 | grep -v -E "RuntimeWarning|ret = ret|var = nanvar|slice" > search7_all.txt || exit 1
sed -n '/search7: the stars that the scatter rule kept out/,$p' search7_all.txt > search7.txt
for n in $PATCHES; do
  $PY -I extra/fake_cliffs7.py "$n" 2>&1 | grep -v -E "RuntimeWarning|ret = ret" > "fake_cliffs7_$n.txt"
done
$PY -I extra/fake_cliffs7.py hot $PATCHES 2>&1 | grep -v -E "RuntimeWarning|ret = ret" > fake_cliffs7_hot.txt
echo "$(date '+%Y-%m-%d %H:%M:%S')  search7 and its fake cliffs done"
