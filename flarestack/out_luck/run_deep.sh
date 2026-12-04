#!/bin/bash
# more draws for TIC 176980970, to firm up how often its own fitted fade reaches the real score
cd "$(dirname "$0")/.."
P=.venv/bin/python
for s in 21 22; do
  $P extra/luck_check.py out_v3 --skip out_v3/left_out.txt --id 176980970 --nsim 100000 --seed $s --save out_luck/deep_s$s > out_luck/deep_s$s.log 2>&1 &
done
wait
echo done
