#!/bin/bash
# The repaired search of 28 November (see afterglow.py, REPAIR): first the made-up fades for every star, which give the
# threshold; then the search itself with that threshold. Saved records only. About two hours on ten cores.
cd "$(dirname "$0")/.."
export FLARESTACK_REPAIR=1
P=.venv/bin/python
$P extra/luck_check.py out_v3 --skip out_v3/left_out.txt --nsim 400 --tag tess --workers 5 --save out_luck/repaired > out_luck/repaired/tess_luck.log 2>&1 &
$P extra/luck_check.py out_kepler --skip out_kepler/hot_stars.txt --nsim 400 --tag kepler --workers 5 --save out_luck/repaired > out_luck/repaired/kepler_luck.log 2>&1 &
wait
echo luck done
