#!/bin/bash
cd "$(dirname "$0")/.."
P=.venv/bin/python
$P extra/luck_check.py out_v3 --skip out_v3/left_out.txt --id 176980970 --nsim 20000 --nofade --dump > out_luck/star_176980970_nofade.log 2>&1
$P extra/luck_check.py out_kepler --skip out_kepler/hot_stars.txt --id 6219880 --nsim 20000 --nofade --dump > out_luck/star_6219880_nofade.log 2>&1
$P extra/luck_check.py out_v3 --skip out_v3/left_out.txt --id 176980970 --nsim 20000 --dump --seed 11 --save out_luck/dump > out_luck/star_176980970_dump.log 2>&1
$P extra/luck_check.py out_kepler --skip out_kepler/hot_stars.txt --id 6219880 --nsim 20000 --dump --seed 11 --save out_luck/dump > out_luck/star_6219880_dump.log 2>&1
echo done
