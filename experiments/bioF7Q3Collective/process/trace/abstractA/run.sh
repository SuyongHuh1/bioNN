set -eu
sed '/^void paths/,$d' ../allocation/test.cpp >core.hpp
g++ -O3 -std=c++17 run.cpp -o run
pids=""
for j in 0 1 2 3 4;do
 a=$((25001+100*j))
 ./run "$a" $((a+99)) <../forget/cuts.txt > raw.$j &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat raw.[0-4] >raw.csv
