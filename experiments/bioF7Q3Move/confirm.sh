#!/bin/bash
# on four cores about ten minutes
cd "$(dirname "$0")"; P=${PY:-python3}; S='{"한표":{"fair":1,"rest":20}}'
r(){ echo "== $1 $2"; $P bench.py "$S" 1240000 $3 $3 "$2" $1.pkl; }
(r made '{}' 64; r big '{"A":384}' 48; r wide '{"G":32}' 48; r sparse '{"A":384,"K":48}' 48) > results.txt
(for n in mushroom soybean optdigits zoo; do r $n "{\"name\":\"$n\"}" 32; done) > real.txt
$P pairs.py made big wide sparse mushroom soybean optdigits zoo > pairs.txt
