#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
ulimit -s 65536
d=${1:-$(mktemp -d)}
mkdir -p "$d"
if [ $# -eq 0 ];then trap 'rm -rf "$d"' EXIT;fi
(cd ../bioF7L18K; python3 make.py) | sed -e '/for(int rev:{0,1})/,$d' -e 's/bool stream=false;/std::function<void(int,int*,int*)> hook;bool stream=false;/' -e 's/int\*V=s.v\[t+3\];/&if(hook)hook(t,Y,nullptr);/' -e '/for(int i=0;i<N;i++)if(X\[i\])for(auto\&u:ol\[i\])/i\   if(hook)hook(t,Y,X);' >"$d/run.cpp"
sed '/ Net graphs/,$d' ../bioF7Org3/probe.inc >>"$d/run.cpp"
cat gate.inc >>"$d/run.cpp"
flag=""
if [[ ${DIRECT:-0} == 1 ]];then python3 ../bioF7Org3/direct.py "$d/run.cpp";flag=-DSELECTOR;fi
python3 ../bioF7Org1/prepare.py "$d"
g++ $flag -std=c++17 -O2 -mavx2 -mno-fma -ffp-contract=off -fno-tree-vectorize -w -I../bioF7L18/noteacher "$d/run.cpp" -o "$d/run"
ids=()
for s in {89030..89033}; do
 for a in 0 1; do
   ARM3=0 "$d/run" "$s" DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 CAP 4096 TL 128 DEP 4 MD 5 NB 16 RD 32 GP 24 END 46 CH 2 PG .001 PRT 0 QP 0 NOIN 1 <"$d/$s-$a.in" >"$d/$s-$a.bin" &
   ids+=($!)
 done
 if (( ${#ids[@]} == 8 ));then for pid in "${ids[@]}";do wait "$pid";done;ids=();fi
done
cat "$d"/8903[0-3]-[01].bin |xz -c >"$d/raw.xz"
if [[ ${DIRECT:-0} == 1 ]]; then cmp "$d/raw.xz" raw.xz;else cp "$d/raw.xz" raw.xz;fi
python3 report.py >summary.txt
sha256sum -c SHA256SUMS
