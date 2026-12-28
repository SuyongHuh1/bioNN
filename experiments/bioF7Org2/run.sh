#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
ulimit -s 65536
d=${1:-$(mktemp -d)}
mkdir -p "$d"
if [ $# -eq 0 ];then trap 'rm -rf "$d"' EXIT;fi
python3 prepare.py "$d"
(cd ../bioF7L18K; python3 make.py) | sed '/for(int rev:{0,1})/,$d' >"$d/org.cpp"
sed '/assert(getchar()==EOF)/d; /Fixed-width integer records/,$d' ../bioF7Org1/org.inc >>"$d/org.cpp"
cat gate.inc >>"$d/org.cpp"
g++ -std=c++17 -O2 -mavx2 -mno-fma -ffp-contract=off -fno-tree-vectorize -w -I../bioF7L18/noteacher "$d/org.cpp" -o "$d/org"
pids=()
for s in {89030..89033}; do
 for f in 0 1;do for l in 0 1;do
   FOLD=$f LAY=$l "$d/org" "$s" DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 CAP 4096 TL 128 DEP 4 MD 5 NB 16 RD 32 GP 24 END 46 CH 2 PG .001 PRT 0 QP 0 NOIN 1 <"$d/$s-$f.in" >"$d/$s-$f-$l.bin" &
   pids+=($!)
 done;done
 for pid in "${pids[@]}"; do wait "$pid"; done; pids=()
done
cat "$d"/*.bin |xz -c >raw.xz
python3 report.py >summary.txt
python3 check.py >check.txt
sha256sum -c SHA256SUMS
