set -eu
cd "$(dirname "$0")"
python control.py
g++ -O3 -std=c++17 -march=native control.cpp -o control
pids=""
for d in 1 4 8 12 20;do ./control "$d" 2 > "replay$d.csv" & pids="$pids $!";done
for p in $pids;do wait "$p";done
python stats.py replay > replay.txt
head -6 replay.txt
