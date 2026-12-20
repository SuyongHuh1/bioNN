set -eu
cd "$(dirname "$0")"
python extend.py
g++ -std=c++17 -O3 -march=native extend.cpp -o extend
for f in 2 4; do
 pids=""
 for d in 4 8 12 20; do ./extend 1900 64 $d $f > "ex${f}_$d.csv" & pids="$pids $!"; done
 for p in $pids; do wait "$p"; done
 python report.py "ex${f}_"
done
