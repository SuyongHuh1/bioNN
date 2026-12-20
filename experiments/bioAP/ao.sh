set -eu
cd "$(dirname "$0")"
python ao.py
g++ -O3 -march=native -std=c++17 ao.cpp -o ao
pids=""
for d in 4 8 12 20; do
 ( for f in 8 16 32; do ./ao 2300 24 $d $f > "ao${d}_$f.csv"; done ) &
 pids="$pids $!"
done
for p in $pids; do wait "$p"; done
python ao_stats.py
