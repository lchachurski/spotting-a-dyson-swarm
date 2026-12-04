#!/bin/bash
# Second stage of the repaired search: the search itself, with the thresholds at which made-up fades give a passing star
# in 1 search of 20 (9.2 for TESS, 8.3 for Kepler; from out_luck/repaired). Writes stage2_repaired.csv in each folder.
cd "$(dirname "$0")/.."
export FLARESTACK_REPAIR=1
P=.venv/bin/python
$P afterglow.py out_v3 --skip out_v3/left_out.txt --threshold 9.2 --workers 6 > search_tess_repaired.txt 2>&1 &
$P afterglow.py out_kepler --skip out_kepler/hot_stars.txt --threshold 8.3 --workers 5 > search_kepler_repaired.txt 2>&1 &
wait
echo search done
