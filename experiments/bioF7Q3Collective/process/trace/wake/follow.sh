set -eu
python3 follow.py
g++ -std=c++17 -O3 -DDIM=48 mature.cpp -o mature
pids=""
for s in 30851 30901 32001 32051;do
 ./mature $s $((s+49)) <../forget/cuts.txt >m$s &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat m30851 m30901 m32001 m32051 >mature.csv
python3 extra.py >extra.txt
