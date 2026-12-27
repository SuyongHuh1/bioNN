#!/bin/bash
# Compare with a build that skips all intermediate checkpoints and
# checks delayed activity by direct summation during stream evaluation.
set -euo pipefail
ulimit -s 65536
d=$(mktemp -d)
trap 'rm -rf "$d"' EXIT
python3 make.py | sed -e 's/^   inspect();$/   ;/' -e 's/^     if(step==128.*inspect();/     if(step==4096)inspect();/' -e '/int\*V=s.v\[t+3\];for/i\   if(stream)for(int i=0;i<N;i++){int sum=0;for(int k=0;k<8;k++){auto e=n.e[i][k];int a=t-e.d;assert(e.d>=1\&\&e.d<=3);sum+=s.w[i][k]*s.x[3+a+(a<0?END:0)][e.j];}assert(sum==Y[i]);}' > "$d/test.cpp"
grep -q 'assert(sum==Y' "$d/test.cpp"
g++ -std=c++17 -O2 -mavx2 -mno-fma -ffp-contract=off -fno-tree-vectorize -w -I../bioF7L18/noteacher "$d/test.cpp" -o "$d/run"
MODE=AB ARM=K LIMIT=0 "$d/run" 89030 DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 CAP 4096 TL 128 DEP 4 MD 5 NB 16 RD 32 GP 24 END 46 CH 2 PG .001 PRT 1 QP 0 NOIN 0 > "$d/got"
if [ "$#" -gt 0 ]; then
 awk -F, '$8==4096' "$1/89030-AB-K-.001-0.csv" > "$d/want"
else
 python3 -c 'import base64,zlib;print(zlib.decompress(base64.b64decode(open("raw.zlib.b64","rb").read())).decode(),end="")' | awk -F, '$2==89030 && $3=="K" && $4==0.001 && $5==0 && $6=="AB" && $8==4096' > "$d/want"
fi
cmp "$d/got" "$d/want"
echo 'K 89030 stream sums and final records OK'
