set -eu
cd "$(dirname "$0")"
g++ -O3 -march=native -std=c++17 extra.cpp -o extra
pids=""
for d in 1 4 8 12 20;do ./extra $d > e$d.csv & pids="$pids $!";done
for p in $pids;do wait $p;done
python extstats.py
