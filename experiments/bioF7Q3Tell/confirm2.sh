#!/bin/bash
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 FROM=1230000
B='{"Odds":{"rest":20},"한 표":{"fair":1,"rest":20}}'
python3 bench.py "$B" 1230000 64 64 '{}' made2.pkl > results2.txt
for n in mushroom soybean optdigits zoo; do echo "== $n"; python3 bench.py "$B" 1231000 32 32 "{\"name\":\"$n\"}" ${n}2.pkl; done > real2.txt
python3 one_broken.py "$B" 12 16 3 > broken2.txt
python3 old.py 'odds2={}' 'new2={"fair":1}' -- 1230000 3 3,5,6,7,8,9; python3 ../bioF7Q3Odds/sum.py /tmp/old_odds2.json /tmp/old_new2.json > old2.txt
python3 oldworlds_vote.py 1230000 1820 > oldworlds2.txt
echo done > /tmp/tell_done2
