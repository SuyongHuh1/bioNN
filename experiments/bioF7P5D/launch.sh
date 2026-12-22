set -euo pipefail
ulimit -s 262144
mkdir raw
g++ -std=c++17 -O3 run.cpp -o run
seq 109000 109127 | xargs -P"$(nproc)" -n1 bash -c './run "$0" 512 >raw/$0.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
