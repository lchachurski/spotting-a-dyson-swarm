#!/bin/bash
cd "$(dirname "$0")/.."
P=.venv/bin/python
$P extra/luck_check.py out_kepler --skip out_kepler/hot_stars.txt --id 6219880 --nsim 20000 --resample 1000 --workers 5 > out_luck/star_6219880_a.log 2>&1
$P extra/luck_check.py out_kepler --skip out_kepler/hot_stars.txt --id 6219880 --nsim 20000 --scatter 0.5 > out_luck/star_6219880_b.log 2>&1
$P extra/luck_check.py out_kepler --skip out_kepler/hot_stars.txt --id 6219880 --nsim 20000 --jitter 0 > out_luck/star_6219880_c.log 2>&1
$P extra/luck_check.py out_kepler --skip out_kepler/hot_stars.txt --nsim 400 --tag kepler --workers 5 > out_luck/kepler_jitter0.25_scatter0.log 2>&1
$P extra/luck_check.py out_kepler --skip out_kepler/hot_stars.txt --nsim 400 --tag kepler --scatter 0.5 --workers 5 > out_luck/kepler_jitter0.25_scatter0.5.log 2>&1
$P extra/luck_check.py out_kepler --skip out_kepler/hot_stars.txt --nsim 400 --tag kepler --jitter 0 --workers 5 > out_luck/kepler_jitter0_scatter0.log 2>&1
echo done
