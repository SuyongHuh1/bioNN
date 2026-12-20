set -eu
cd "$(dirname "$0")"
g++ -O3 -std=c++17 small.cpp -o small
for m in {0..7};do ./small "$m" <tasks.in > s$m.csv & done
wait
