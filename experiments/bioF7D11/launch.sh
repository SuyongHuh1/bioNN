set -euo pipefail
python3 build.py
g++ -std=c++17 -O3 run.cpp -o run
./run 85000 85002 dev >dev.csv
cmp ref.csv dev.csv
mkdir raw
seq 87000 2 87062 | xargs -P 4 -n1 bash -c './run "$0" "$(($0+2))" >raw/$0.csv || exit 255'
sha256sum raw/*.csv >hashes.txt
