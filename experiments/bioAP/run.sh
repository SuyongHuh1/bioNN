set -eu
cd "$(dirname "$0")"
python gen.py
g++ -std=c++17 -O3 -march=native test.cpp -o test
pids=""
for d in 4 8 12 20; do
 ( for f in 8 16 32; do ./test 2100 24 $d $f > "t${d}_$f.csv"; done ) &
 pids="$pids $!"
done
for p in $pids; do wait "$p"; done
python report.py
