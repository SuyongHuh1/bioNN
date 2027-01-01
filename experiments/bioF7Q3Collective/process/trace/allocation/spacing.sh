set -eu
python3 spacing.py
g++ -O3 -std=c++17 spacing.cpp -o spacing
pids=""
for i in 23001 23101 23201 23301 23401;do
 ./spacing "$i" "$((i+99))" paths K <../forget/cuts.txt > s.$i &
 pids="$pids $!"
done
for pid in $pids;do wait "$pid";done
awk 'FNR>1||NR==1' s.23??? >spacing.csv
