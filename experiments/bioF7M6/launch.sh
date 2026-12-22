set -euo pipefail
ulimit -s 32768
mkdir raw
python3 build.py
g++ -O3 -std=c++17 run.cpp -o run
./run -1 > dev.csv
cmp ref.csv dev.csv
seq 0 31 | xargs -n1 -P8 bash -c './run "$0" >raw/$0.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
