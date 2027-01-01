set -eu
python3 extra.py
g++ -std=c++17 -O3 extra.cpp -o extra
pids=""
for i in 20001 20101 20201 20301 20401;do
 ./extra "$i" "$((i+99))" paths HIOX <../forget/cuts.txt > e.$i &
 pids="$pids $!"
done
./extra 20001 20500 mix HIO <../forget/cuts.txt > emix.csv &
pids="$pids $!"
for pid in $pids;do wait "$pid";done
awk 'FNR>1||NR==1' e.20??? > epaths.csv
