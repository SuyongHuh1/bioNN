set -eu
python3 hard.py
g++ -O3 -std=c++17 -DDIM=48 hard.cpp -o hard
pids=""
for i in 32601 32626 32651 32676;do
 ./hard $i $((i+24)) <../forget/cuts.txt >h$i &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat h32601 h32626 h32651 h32676 >hard.csv
