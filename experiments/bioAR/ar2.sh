set -eu
cd "$(dirname "$0")"
g++ -O3 -std=c++17 -march=native ar2.cpp -o ar2
pids=""
for d in 4 8 12 20; do ./ar2 $d > "b${d}.csv" & pids="$pids $!";done
for p in $pids;do wait "$p";done
