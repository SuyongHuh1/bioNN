set -eu
python3 follow.py
g++ -O3 -std=c++17 f.cpp -o f
pids=""
for m in -2 -24 -36;do
 for j in 0 1 2;do
 a=$((28501+167*j))
 b=$((a+166))
 if [ "$b" -gt 29000 ];then b=29000;fi
 ./f "$m" 0 "$a" "$b" <../forget/cuts.txt >part.$m.$j &
 pids="$pids $!"
 done
done
for p in $pids;do wait "$p";done
cat part.-2.? part.-24.? part.-36.? >follow.csv
