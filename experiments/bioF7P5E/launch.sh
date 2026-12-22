set -euo pipefail
ulimit -s 262144
mkdir raw
g++ -std=c++17 -O3 run.cpp -o run
for c in "0 0" "0 3" "1 0" "1 3"; do for s in $(seq 110000 110127); do echo "$s $c"; done; done | xargs -P"$(nproc)" -L1 bash -c './run "$0" "$1" "$2" >raw/$1$2_$0.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
