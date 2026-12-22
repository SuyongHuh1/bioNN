set -euo pipefail
ulimit -s 32768
python3 build.py
g++ -O3 -std=c++17 run.cpp -o run
./run 103000 dev >dev.csv
cmp ref.csv dev.csv
mkdir raw
seq 104000 104063 | xargs -P8 -n1 bash -c './run "$0" >raw/$0.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
