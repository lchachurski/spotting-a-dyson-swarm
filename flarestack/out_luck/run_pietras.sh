#!/bin/bash
# Test 16, all stars: the repaired search with the average two-profile shape (B1 and B2) of Pietras et al. 2022 in place of
# Davenport's template (FLARESTACK_TEMPLATE, see profiles.py). As run_repaired.sh and run_repaired_search.sh: first the
# made-up fades for every star, then the threshold from them (the score at which 5% of made-up searches contain a star
# meeting all conditions, rounded to 0.1, as 9.2 and 8.3 were), then the search with that threshold. Saved records only.
# Writes out_luck/pietras_B1B2/ and out_v3/stage2_repaired_pietras_B1B2.csv, out_kepler/stage2_repaired_pietras_B1B2.csv.
# About three hours on ten cores. Started on 7 December 2026 for the night.
cd "$(dirname "$0")/.."
export FLARESTACK_REPAIR=1 FLARESTACK_TEMPLATE=pietras_B1B2
P=.venv/bin/python
OUT=out_luck/pietras_B1B2
mkdir -p $OUT
date '+start %F %T' > $OUT/run.log
$P extra/machine_check.py >> $OUT/run.log 2>&1
$P extra/luck_check.py out_v3 --skip out_v3/left_out.txt --nsim 400 --tag tess --workers 5 --save $OUT > $OUT/tess_luck.log 2>&1 &
$P extra/luck_check.py out_kepler --skip out_kepler/hot_stars.txt --nsim 400 --tag kepler --workers 5 --save $OUT > $OUT/kepler_luck.log 2>&1 &
wait
date '+made-up fades done %F %T' >> $OUT/run.log
$P extra/machine_check.py >> $OUT/run.log 2>&1
thr() { $P -c "
import numpy as np
d = np.load('$OUT/$1_jitter0.25_scatter0.npz'); Z, F = d['z'], d['flags']
ok = np.isfinite(Z) & (F == 31)
zm = np.where(ok, Z, -np.inf).max((0, 1)); zm = np.where(np.isfinite(zm), zm, -9.0)
print('%.1f' % np.percentile(zm, 95))"; }
TT=$(thr tess); TK=$(thr kepler)
echo "thresholds from the made-up fades: TESS $TT, Kepler $TK (published, Davenport's template: 9.2 and 8.3)" >> $OUT/run.log
$P afterglow.py out_v3 --skip out_v3/left_out.txt --threshold $TT --workers 6 > $OUT/search_tess.txt 2>&1 &
$P afterglow.py out_kepler --skip out_kepler/hot_stars.txt --threshold $TK --workers 5 > $OUT/search_kepler.txt 2>&1 &
wait
date '+search done %F %T' >> $OUT/run.log
$P extra/machine_check.py >> $OUT/run.log 2>&1
