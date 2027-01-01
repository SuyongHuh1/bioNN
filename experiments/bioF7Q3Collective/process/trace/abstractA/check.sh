set -eu
sed '/^    for(int k=0;k<8;k++)(k<6/s/for(int k=0;k<8;k++)/for(int k:{0,3})/; /^ b.finish();$/r check.inc' run.cpp >check.cpp
g++ -O3 -std=c++17 check.cpp -o check
pids=""
for j in 0 1 2 3 4;do
 a=$((25501+100*j))
 ./check "$a" $((a+99)) <../forget/cuts.txt >check.$j &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat check.[0-4] >check.csv
