set -euo pipefail
ulimit -s 32768
mkdir raw
g++ -std=c++17 -O3 run.cpp -o run
for i in {84000..84003}; do ./run "$i" dev; done >dev.csv
cmp dev.csv ref.csv
seq 90000 90031 | xargs -n1 -P8 bash -c './run "$0" >raw/$0.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
