#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
ulimit -s 65536
d=${1:-$(mktemp -d)}
mkdir -p "$d"
if [ $# -eq 0 ];then trap 'rm -rf "$d"' EXIT;fi
(cd ../bioF7L18K; python3 make.py) | sed -e '/for(int rev:{0,1})/,$d' -e 's/bool stream=false;/std::function<void(int,int*)> hook;bool stream=false;/' -e 's/int\*V=s.v\[t+3\];/&if(hook)hook(t,Y);/' >"$d/run.cpp"
sed '/ Net graphs/,$d' ../bioF7Org3/probe.inc >>"$d/run.cpp"
sed -e "/ static int buf/i\ for(int i:rd)put(i);" -e "/     for(int t=25;/,/^   }$/c\     for(int t=29;t<46;t++)for(int group=0;group<2;group++){unsigned v=0;for(int k=0;k<32;k++)v|=unsigned(z.s.x[t+3][group?rd[k]:recv[k]])<<k;fwrite(\&v,4,1,stdout);} }" ../bioF7Org5/join.inc >>"$d/run.cpp"
flag=""
if [[ ${DIRECT:-0} == 1 ]];then python3 ../bioF7Org3/direct.py "$d/run.cpp";flag=-DQUEUE;fi
g++ $flag -std=c++17 -O2 -mavx2 -mno-fma -ffp-contract=off -fno-tree-vectorize -w -I../bioF7L18/noteacher "$d/run.cpp" -o "$d/run"
ids=()
for s in {89030..89033}; do
   ARM3=0 "$d/run" "$s" DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 CAP 4096 TL 128 DEP 4 MD 5 NB 16 RD 32 GP 24 END 46 CH 2 PG .001 PRT 0 QP 0 NOIN 1 >"$d/$s.bin" &
 ids+=($!)
done
for pid in "${ids[@]}";do wait "$pid";done
for s in {89030..89033};do
 xz -c "$d/$s.bin" >"$d/$s.xz"
 if [[ ${DIRECT:-0} == 1 ]];then cmp "$d/$s.xz" "$s.xz";else cp "$d/$s.xz" "$s.xz";fi
done
python3 report.py >summary.txt
sha256sum -c SHA256SUMS
