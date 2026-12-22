set -euo pipefail
ulimit -s 32768
mkdir raw
python3 build.py
g++ -std=c++17 -O3 run.cpp -o run
seq 101000 101031 | xargs -n1 -P8 bash -c './run "$0" >raw/$0.csv || exit 255'
sha256sum raw/* >hashes.txt
