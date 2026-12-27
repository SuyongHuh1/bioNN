#!/bin/bash
set -euo pipefail
ulimit -s 65536
d=$(mktemp -d)
echo "$d" >&2
python3 make.py "$1" >"$d/main.cpp"
g++ -std=c++17 -O2 -mavx2 -mno-fma -ffp-contract=off -fno-tree-vectorize -w -I../bioF7L18/noteacher "$d/main.cpp" -o "$d/run"
args=(DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 CAP 4096 TL 128 DEP 4 MD 5 NB 16 RD 32 GP 24 END 46 CH 2)
one(){
 if [[ $1 == probe ]]; then
   "$d/run" "$2" "${args[@]}" PG .001 PRT 1 >"$d/$2" 2>"$d/$2.err"
 else
   for p in .001 .003; do
    for k in 0 1 3; do for u in 0 4; do
     "$d/run" "$2" "${args[@]}" PG "$p" PRT "$k" QP "$u"
    done; done
   done >"$d/$2"
   "$d/run" "$2" "${args[@]}" PG .001 NOIN 1 >>"$d/$2"
 fi
}
for s in {89030..89033}; do one "$1" "$s" & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
cat "$d"/8903? |grep -E '^(edge|pair|time|budget),'
