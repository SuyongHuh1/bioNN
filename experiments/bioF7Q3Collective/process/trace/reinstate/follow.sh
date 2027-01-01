set -eu
python3 follow.py
g++ -O3 -std=c++17 f.cpp -o f
pids=""
for m in 24 36;do
 for j in 0 1 2 3;do
 a=$((29501+125*j))
 ./f "$m" "$a" $((a+124)) <../forget/cuts.txt >part.$m.$j &
 pids="$pids $!"
 done
done
for p in $pids;do wait "$p";done
cat part.24.? part.36.? >follow.csv
