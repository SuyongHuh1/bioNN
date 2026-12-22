set -euo pipefail
ulimit -s 262144
mkdir raw
g++ -std=c++17 -O3 run.cpp -o run
seq 99800 99863 | xargs -P"$(nproc)" -n1 bash -c './run "$0" 0 -1 >raw/$0.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
