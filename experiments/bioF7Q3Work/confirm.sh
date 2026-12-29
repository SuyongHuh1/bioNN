#!/bin/bash
# about half an hour on four cores
cd "$(dirname "$0")"; P=${PY:-python3}; S='{"기준":{"fair":1,"rest":20},"가벼운":{"fair":1,"tire":0,"tie":0,"hush":1,"rest":20}}'
r(){ echo "== $1 $2"; $P bench.py "$S" 1250000 $3 $3 "$2" $1.pkl; }
(r a96 '{}' 48; r a384 '{"A":384}' 48; r a1536 '{"A":1536}' 32; r a4096 '{"A":4096}' 16; r k48 '{"A":1536,"K":48}' 32) > results.txt
(for n in mushroom soybean optdigits zoo; do r $n "{\"name\":\"$n\"}" 32; done) > real.txt
$P pairs.py a96 a384 a1536 a4096 k48 mushroom soybean optdigits zoo > pairs.txt
FROM=1250000 $P one_broken.py "$S" 12 16 3 > broken.txt
$P old.py 'base={"fair":1}' 'light={"fair":1,"tire":0,"tie":0,"hush":1}' -- 1250000 3 3,5,6,7,8,9; $P ../bioF7Q3Odds/sum.py /tmp/old_base.json /tmp/old_light.json > old.txt
$P oldworlds.py 1250000 1860 > oldworlds.txt
