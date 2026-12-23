set -euo pipefail
mkdir -p raw
g++ -std=c++17 -O3 -mavx2 run.cpp -o run
g++ -std=c++17 -O3 -mavx2 run2.cpp -o run2
T="FZ .2 G0 3 G1 3 G2 3 VL 1"; M="MB 512 YB .1 NE 32 OV 4 VA 1"
cat >configs.txt <<X2
s-fixed run $T
s-own run $T EI .1
s-err run $T EI .1 EM 1
s-own-cellerr run $T EI .1 WM 2
back-count run2 $M
back-err run2 $M UM 1 UE .3
s64-fixed run $T NE 64 OV 5
s64-err run $T NE 64 OV 5 EI .1 EM 1
b-own run $T MA 2048 EI .1
b-err run $T MA 2048 EI .1 EM 1
b64-own run $T MA 2048 EI .1 NE 64 OV 5
b64-err run $T MA 2048 EI .1 EM 1 NE 64 OV 5
X2
# 이미 끝난 파일은 건너뛴다. 파일은 다 쓰인 뒤에만 제 이름을 갖는다
while read -r n b c; do for s in $(seq 122000 122127); do [ -e "raw/${n}_$s.csv" ] || echo "$n $b $s $c"; done; done <configs.txt | xargs -r -P"$(nproc)" -L1 bash -c 'n=$0; b=$1; s=$2; shift; f=raw/${n}_$s; ./$b "$@" >$f.tmp && mv $f.tmp $f.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
