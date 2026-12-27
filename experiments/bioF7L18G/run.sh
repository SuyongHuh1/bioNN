#!/bin/bash
set -euo pipefail
ulimit -s 65536
d=$(mktemp -d)
echo "$d" >&2
python3 make.py >"$d/main.cpp"
g++ -std=c++17 -O2 -mavx2 -mno-fma -ffp-contract=off -fno-tree-vectorize -w -I../bioF7L18/noteacher "$d/main.cpp" -o "$d/run"
args=(DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 CAP 4096 TL 128 DEP 4 MD 5 NB 16 RD 32 GP 24 END 46 CH 2)
one(){
 for k in 1 3 4 5 6; do
  "$d/run" "$1" "${args[@]}" PG "$2" PRT "$k"
 done
}
for s in {89030..89033}; do for pg in .001 .003;do
 one "$s" "$pg" >"$d/$s$pg" & pids+=($!)
done;done
for p in "${pids[@]}"; do wait "$p"; done
cat "$d"/8903?.00? |grep -E '^(path|effect|mass|budget|delay|exclude),'
