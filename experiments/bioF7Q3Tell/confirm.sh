#!/bin/bash
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
B='{"Broad":{"odds":0,"rest":20},"Odds":{"rest":20},"새":{"aim":4,"fair":1,"up":0.2,"rest":20},"새8":{"aim":8,"fair":1,"up":0.2,"rest":20}}'
python3 bench.py "$B" 1220000 64 64 '{}' made.pkl > results.txt
for n in mushroom soybean optdigits zoo; do echo "== $n"; python3 bench.py "$B" 1221000 32 32 "{\"name\":\"$n\"}" $n.pkl; done > real.txt
(python3 one_broken.py "$B" 12 16 3; echo "-- 하나씩 띄엄띄엄 겪을 때"; python3 one_broken.py "$B" 12 1 2) > broken.txt
python3 old.py 'odds={}' 'new={"aim":4,"fair":1,"up":0.2}' -- 1220000 3 3,5,6,7,8,9; python3 ../bioF7Q3Odds/sum.py /tmp/old_odds.json /tmp/old_new.json > old.txt
python3 oldworlds.py 1220000 1780 > oldworlds.txt
echo done > /tmp/tell_done
