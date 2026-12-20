set -eu
cd "$(dirname "$0")"
g++ -O3 -march=native -std=c++17 au.cpp -o au
for d in 1 4 8 12 20;do ./au $d > "raw$d.csv";done
