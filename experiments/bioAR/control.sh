set -eu
cd "$(dirname "$0")"
python control.py
g++ -O3 -std=c++17 -march=native control.cpp -o control
pids=""
for d in 4 8 12 20;do
 (for q in 2 3;do ./control $d $q > "c${q}_$d.csv";done)& pids="$pids $!"
done
for p in $pids;do wait "$p";done
