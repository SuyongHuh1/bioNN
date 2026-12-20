set -eu
cd "$(dirname "$0")"
g++ -O3 -march=native -std=c++17 deep.cpp -o deep
for d in 8 12 20;do ./deep $d > d$d.csv & done
wait
