set -euo pipefail
mkdir -p raw
g++ -std=c++17 -O3 run.cpp -o run
for b in .03 0; do for v in 0 1 2; do echo "bx$b-learn$v BX $b VL $v"; done; done >configs.txt
# 이미 끝난 파일은 건너뛴다. 파일은 다 쓰인 뒤에만 제 이름을 갖는다
while read -r n c; do for s in $(seq 119000 119127); do [ -e "raw/${n}_$s.csv" ] || echo "$n $s $c"; done; done <configs.txt | xargs -r -P"$(nproc)" -L1 bash -c 'n=$0; s=$1; f=raw/${n}_$s; ./run "$@" >$f.tmp && mv $f.tmp $f.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
