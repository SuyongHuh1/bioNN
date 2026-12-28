#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
ulimit -s 65536
d=${1:-$(mktemp -d)}
mkdir -p "$d"
if [ $# -eq 0 ];then trap 'rm -rf "$d"' EXIT;fi
(cd ../bioF7L18K; python3 make.py) | sed '/for(int rev:{0,1})/,$d' >"$d/run.cpp"
cat probe.inc >>"$d/run.cpp"
if [[ ${DIRECT:-0} == 1 ]];then python3 direct.py "$d/run.cpp";fi
g++ -std=c++17 -O2 -mavx2 -mno-fma -ffp-contract=off -fno-tree-vectorize -w -I../bioF7L18/noteacher "$d/run.cpp" -o "$d/run"
ids=()
for s in {89030..89033}; do
 for a in 0 1 2 3; do
   ARM3=$a "$d/run" "$s" DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 CAP 4096 TL 128 DEP 4 MD 5 NB 16 RD 32 GP 24 END 46 CH 2 PG .001 PRT 0 QP 0 NOIN 1 >"$d/$s-$a.bin" &
   ids+=($!)
 done
 if (( ${#ids[@]} == 8 ));then for pid in "${ids[@]}";do wait "$pid";done;ids=();fi
done
for s in {89030..89033};do cat "$d/$s"-*.bin |xz -c >"$d/$s.xz"; if [[ ${DIRECT:-0} == 1 ]]; then cmp "$d/$s.xz" "$s.xz";else cp "$d/$s.xz" "$s.xz";fi;done
python3 report.py >summary.txt
python3 audit.py
python3 plot.py
sha256sum -c SHA256SUMS
