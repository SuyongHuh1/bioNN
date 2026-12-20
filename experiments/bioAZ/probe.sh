set -eu
cd "$(dirname "$0")"
g++ -O3 -march=native -std=c++17 probe.cpp -o probe
for d in 1 4 8 12 20;do ./probe $d > p$d.csv;done
python probe.py
