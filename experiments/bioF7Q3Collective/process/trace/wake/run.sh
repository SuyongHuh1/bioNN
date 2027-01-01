set -eu
(cd ../split && python3 build.py && python3 follow.py)
(cd ../capacity && python3 build.py)
python3 make.py
for d in 48 96;do
 g++ -std=c++17 -O3 -DDIM=$d wake.cpp -o w$d
done
pids=""
for d in 48 96;do
 for s in 30851 30901 32001 32051;do
 ./w$d $s $((s+49)) <../forget/cuts.txt >x$d.$s &
 pids="$pids $!"
 done
done
for p in $pids;do wait "$p";done
for d in 48 96;do
 for s in 30851 30901 32001 32051;do cat x$d.$s;done
done >raw.csv
python3 stats.py >results.txt
