set -euo pipefail
ulimit -s 32768
cmp ref.csv replayed.csv
python3 build.py
g++ -std=c++17 -O3 run.cpp -o run
mkdir raw
seq 103000 103063 | xargs -P8 -n1 bash -c './run "$0" >raw/$0.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
