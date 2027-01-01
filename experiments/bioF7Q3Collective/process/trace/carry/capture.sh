set -eu
sed '/^void paths/,$d' ../allocation/test.cpp >core.hpp
sed '/^    for(int k=0;k<8;k++)(k<6/s/for(int k=0;k<8;k++)/for(int k:{0,3})/; /^ b.finish();$/r capture.inc' ../abstractA/run.cpp >capture.cpp
g++ -O3 -std=c++17 capture.cpp -o capture
pids=""
for j in 0 1 2 3 4;do
 a=$((25501+200*j))
 ./capture "$a" $((a+199)) <../forget/cuts.txt >state.$j &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat state.[0-4] >state.bin
