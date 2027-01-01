set -eu
python3 extra.py
g++ -O3 -std=c++17 -DDIM=48 extra.cpp -o extra
pids=""
for i in 32501 32526 32551 32576;do
 ./extra $i $((i+24)) <../forget/cuts.txt >x$i &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat x32501 x32526 x32551 x32576 >extra.csv
