set -eu
cd "$(dirname "$0")"
g++ -O3 -std=c++17 -march=native ar.cpp -o ar
pids=""
for d in 4 8 12 20; do
 (for f in 8 16 32;do ./ar 2400 80 $d $f > "a${d}_$f.csv";done)& pids="$pids $!"
done
for p in $pids; do wait "$p";done
