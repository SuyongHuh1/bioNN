set -euo pipefail
mkdir raw
python3 build.py
g++ -std=c++17 -O3 run.cpp -o run
./run 85000 85002 dev >dev.csv
cmp dev.csv ../bioF7D13/dev.csv
seq 89000 4 89060 | xargs -P 4 -n1 bash -c './run "$0" "$(($0+4))" >raw/$0.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
