set -eu
cd "$(dirname "$0")"
python gen.py
g++ -O3 -march=native -std=c++17 confirm.cpp -o confirm
for d in 4 8 12 20; do ./confirm 1300 120 $d > check$d.csv & done
wait
python report.py check
