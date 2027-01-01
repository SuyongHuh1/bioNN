set -eu
python3 code.py
g++ -O3 -std=c++17 code.cpp -o code
pids=""
for m in O K B;do
 ./code 21501 22000 paths "$m" <../forget/cuts.txt > c.$m &
 pids="$pids $!"
 ./code 21501 22000 mix "$m" <../forget/cuts.txt > z.$m &
 pids="$pids $!"
done
for pid in $pids;do wait "$pid";done
awk 'FNR>1||NR==1' c.O c.K c.B >cpaths.csv
awk 'FNR>1||NR==1' z.O z.K z.B >cmix.csv
python3 stats.py c
