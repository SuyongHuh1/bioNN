set -euo pipefail
ulimit -s 32768
mkdir raw replay
python3 build.py
g++ -std=c++17 -O3 run.cpp -o run
seq 103000 103063 | xargs -P8 -n1 bash -c './run "$0" >raw/$0.csv || exit 255'
cat replay/*.csv >actual.csv
cmp actual.csv ref.csv
sha256sum raw/*.csv >hashes.txt
