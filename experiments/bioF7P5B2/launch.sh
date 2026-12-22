set -euo pipefail
ulimit -s 262144
mkdir raw recheck
g++ -std=c++17 -O3 run.cpp -o run
g++ -std=c++17 -O3 recheck.cpp -o check12
seq 106000 106255 | xargs -P"$(nproc)" -n1 bash -c './check12 "$0" 0 -1 >recheck/$0.csv || exit 255'
seq 105000 105127 | xargs -P"$(nproc)" -n1 bash -c './run "$0" 0 -1 2048 >raw/$0.csv || exit 255'
sha256sum raw/*.csv recheck/*.csv >hashes.txt
