set -euo pipefail
mkdir -p raw
g++ -std=c++17 -O3 run.cpp -o run
T="FZ .2 G0 3 G1 3 G2 3"
cat >configs.txt <<X2
s $T VL 1
s-in.01 $T VL 1 EI .01
s-in.1 $T VL 1 EI .1
b $T VL 1 MA 2048
b-rand $T VL 1 MA 2048 IW 1
b-in.1 $T VL 1 MA 2048 EI .1
b-in.1-same $T VL 0 MA 2048 EI .1
b-v2 $T VL 2 MA 2048
b-v2-in.1 $T VL 2 MA 2048 EI .1
X2
# 이미 끝난 파일은 건너뛴다. 파일은 다 쓰인 뒤에만 제 이름을 갖는다
while read -r n c; do for s in $(seq 121000 121127); do [ -e "raw/${n}_$s.csv" ] || echo "$n $s $c"; done; done <configs.txt | xargs -r -P"$(nproc)" -L1 bash -c 'n=$0; s=$1; f=raw/${n}_$s; ./run "$@" >$f.tmp && mv $f.tmp $f.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
