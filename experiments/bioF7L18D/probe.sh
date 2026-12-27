#!/bin/bash
set -euo pipefail
ulimit -s 65536
d=$(mktemp -d)
trap 'rm -r "$d"' EXIT
python3 - <<'PY' >"$d/run.cpp"
from pathlib import Path
s=Path('../bioF7L18/noteacher/run.cpp').read_text()
key='if(fr){z.sig(1,1,z.up,z.dn);'
assert s.count(key)==1
print(s.replace(key,key+Path('probe.inc').read_text()))
PY
g++ -std=c++17 -O2 -mavx2 -mno-fma -ffp-contract=off -fno-tree-vectorize -w -I../bioF7L18/noteacher "$d/run.cpp" -o "$d/run"
for s in {89030..89033}; do
 "$d/run" "$s" DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 CAP 4096 TL 128 DEP 4 MD 5 NB 16 PG .001 RD 32 GP 24 END 46 PRT 1 CH 2 |grep -E '^(edge|pair),'
done
