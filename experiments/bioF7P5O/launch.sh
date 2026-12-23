set -euo pipefail
mkdir -p raw
g++ -std=c++17 -O3 run.cpp -o run
W="MA 1024 KA 16"; T="FZ .2 G0 5 G1 3 G2 1"
cat >configs.txt <<X2
base-same VL 0
base VL 1
weak VL 1 G0 3 G1 3 G2 3
decay VL 1 G0 5 G1 3 G2 1
rest VL 1 FZ .2
rest-weak VL 1 FZ .2 G0 3 G1 3 G2 3
rest-decay VL 1 $T
rest-rise VL 1 FZ .2 G0 1 G1 3 G2 5
wide VL 1 $W
wide-even VL 1 $W PC .25
wide-restdecay VL 1 $W $T
wide-even-restdecay VL 1 $W PC .25 $T
X2
# 이미 끝난 파일은 건너뛴다. 파일은 다 쓰인 뒤에만 제 이름을 갖는다
while read -r n c; do for s in $(seq 120000 120127); do [ -e "raw/${n}_$s.csv" ] || echo "$n $s $c"; done; done <configs.txt | xargs -r -P"$(nproc)" -L1 bash -c 'n=$0; s=$1; f=raw/${n}_$s; ./run "$@" >$f.tmp && mv $f.tmp $f.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
