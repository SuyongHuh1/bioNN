set -eu
cd "$(dirname "$0")"
python gen.py
g++ -O3 -march=native -std=c++17 follow.cpp -o follow
for d in 1 4 8 12 20; do ./follow $d > "extra$d.csv" & done
wait
python stats.py extra
