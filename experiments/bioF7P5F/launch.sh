set -euo pipefail
ulimit -s 262144
mkdir raw
g++ -std=c++17 -O3 run.cpp -o run
# 배우는 때, 바깥이 맞춰 준 붙듦, 버팀, 길이 변화
for c in "0 0 0 0" "1 0 0 0" "1 3 0 0" "1 0 1 0" "1 0 0 1" "1 0 1 1" "0 0 1 1"; do for s in $(seq 111000 111127); do echo "$s $c"; done; done | xargs -P"$(nproc)" -L1 bash -c './run "$0" "$@" >raw/$1$2$3$4_$0.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
