set -eu
python3 follow.py
g++ -O3 -std=c++17 follow.cpp -o follow
pids=""
for i in 22501 22601 22701 22801 22901;do
 ./follow "$i" "$((i+99))" paths OK <../forget/cuts.txt > f.$i &
 pids="$pids $!"
done
for pid in $pids;do wait "$pid";done
awk 'FNR>1||NR==1' f.22??? >follow.csv
