set -eu
python3 window.py
g++ -O3 -std=c++17 early.cpp -o early
pids=""
for v in A24 G24 H0 H24 H48 J24;do
 ./early "${v:0:1}" "${v:1}" 31001 31250 M <../forget/cuts.txt >"e.$v" &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat e.[A-Z][0-9]* >early.csv
