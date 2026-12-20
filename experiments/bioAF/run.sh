set -eu
cd "$(dirname "$0")"
g++ -O3 -march=native -std=c++17 af.cpp -o af
for d in 4 8 12 20; do ./af 1200 60 $d > raw$d.csv & done
wait
