set -euo pipefail
ulimit -s 262144
mkdir raw
g++ -std=c++17 -O3 run.cpp -o run
seq 108000 108127 | xargs -P"$(nproc)" -n1 bash -c './run "$0" .0625 0 3 512 6 >raw/$0.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
