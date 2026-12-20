set -eu
cd "$(dirname "$0")"
python follow.py
g++ -O3 -std=c++17 -march=native follow.cpp -o follow
pids=""
for d in 4 8 12 20;do
 (for q in 2 3;do ./follow $d $q > "f${q}_$d.csv";done)& pids="$pids $!"
done
for p in $pids;do wait "$p";done
