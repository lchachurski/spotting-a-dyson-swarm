#!/bin/bash
cd "$(dirname "$0")/.."
P=.venv/bin/python
$P extra/luck_check.py out_v3 --skip out_v3/left_out.txt --nsim 400 --tag tess --workers 5 > out_luck/tess_jitter0.25_scatter0.log 2>&1
$P extra/luck_check.py out_v3 --skip out_v3/left_out.txt --nsim 400 --tag tess --scatter 0.5 --workers 5 > out_luck/tess_jitter0.25_scatter0.5.log 2>&1
$P extra/luck_check.py out_v3 --skip out_v3/left_out.txt --nsim 400 --tag tess --jitter 0 --workers 5 > out_luck/tess_jitter0_scatter0.log 2>&1
echo done
