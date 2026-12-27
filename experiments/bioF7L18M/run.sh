#!/bin/bash
set -euo pipefail
ulimit -s 65536
export OPENBLAS_NUM_THREADS=1
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
(cd ../bioF7L18K; python3 make.py) | sed '/^ unique_ptr<Z> saved;/,$d' > "$d/f.cpp"
cat probe.inc >> "$d/f.cpp"
g++ -std=c++17 -O2 -mavx2 -mno-fma -ffp-contract=off -fno-tree-vectorize -w -I../bioF7L18/noteacher "$d/f.cpp" -o "$d/f"
export MODE=AB ARM=R LIMIT=0
for s in {89030..89033};do
 "$d/f" "$s" DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 CAP 4096 TL 128 DEP 4 MD 5 NB 16 RD 32 GP 24 END 46 CH 2 PG .001 PRT 0 QP 0 NOIN 1 > "$d/$s"
 xz -c "$d/$s" > "$s.xz"
done
python3 measure.py
python3 report.py > summary.txt
python3 verify.py
python3 plot.py
