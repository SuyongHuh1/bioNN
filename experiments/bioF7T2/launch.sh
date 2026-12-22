set -euo pipefail
ulimit -s 32768
python3 build.py
g++ -std=c++17 -O3 run.cpp -o run
./run 101000 dev >dev.csv
cmp dev.csv ref.csv
mkdir raw
seq 102000 102031 | xargs -n1 -P8 bash -c './run "$0" >raw/$0.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
