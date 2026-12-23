set -euo pipefail
mkdir -p raw
g++ -std=c++17 -O3 run.cpp -o run
G="LC 0 SP 0 S0 1 OV 5 NE 128 GR 1"; K="$G MO 2 GA .3 DEL .02"
{ while read -r n c; do echo "$n-sense $c ID 0"; echo "$n-group $c ID 1"; done <<X2
base $K
cellshare $K RU 1 BU 64
moment $K MU 6
yield $K BX .03
nofade $G MO 0 DEL 0
X2
} >configs.txt
# 이미 끝난 파일은 건너뛴다. 파일은 다 쓰인 뒤에만 제 이름을 갖는다
while read -r n c; do for s in $(seq 117000 117127); do [ -e "raw/${n}_$s.csv" ] || echo "$n $s $c"; done; done <configs.txt | xargs -r -P"$(nproc)" -L1 bash -c 'n=$0; s=$1; f=raw/${n}_$s; ./run "$@" >$f.tmp && mv $f.tmp $f.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
