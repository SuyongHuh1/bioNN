set -euo pipefail
mkdir -p raw
g++ -std=c++17 -O3 -mavx2 run.cpp -o run
T="FZ .2 G0 3 G1 3 G2 3"; R="EI .1 EM 1"
cat >configs.txt <<X2
same-fixed $T VL 0
same-err $T VL 0 $R
big2-own $T VL 2 MA 2048 EI .1
big2-err $T VL 2 MA 2048 $R
rand-err $T VL 1 $R
part-fixed $T VL 1 ZP 8
part-own $T VL 1 ZP 8 EI .1
part-err $T VL 1 ZP 8 $R
part-err-reach16 $T VL 1 ZP 8 $R RC 16
part-err-fire $T VL 1 ZP 8 $R RS 1
X2
# 이미 끝난 파일은 건너뛴다. 파일은 다 쓰인 뒤에만 제 이름을 갖는다
while read -r n c; do for s in $(seq 123000 123127); do [ -e "raw/${n}_$s.csv" ] || echo "$n $s $c"; done; done <configs.txt | xargs -r -P"$(nproc)" -L1 bash -c 'n=$0; s=$1; f=raw/${n}_$s; ./run "$@" >$f.tmp && mv $f.tmp $f.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
