set -eu
g++ -O3 -std=c++17 -DDIM=48 cycles.cpp -o cycles
pids=""
for i in 32401 32426 32451 32476;do
 ./cycles $i $((i+24)) <../forget/cuts.txt >p$i &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat p32401 p32426 p32451 p32476 >cycles.csv
