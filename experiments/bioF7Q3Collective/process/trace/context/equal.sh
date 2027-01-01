set -eu
g++ -O3 -std=c++17 -DDIM=48 equal.cpp -o equal
pids=""
for i in 32101 32126 32151 32176;do
 ./equal $i $((i+24)) <../forget/cuts.txt >e$i &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat e32101 e32126 e32151 e32176 >equal.csv
