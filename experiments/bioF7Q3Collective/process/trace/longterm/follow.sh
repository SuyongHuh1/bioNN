set -eu
python3 follow.py
g++ -O3 -std=c++17 follow.cpp -o follow
pids=""
for i in 21001 21101 21201 21301 21401;do
 ./follow "$i" "$((i+99))" paths OGS <../forget/cuts.txt > f.$i 2> d.$i &
 pids="$pids $!"
done
for pid in $pids;do wait "$pid";done
awk 'FNR>1||NR==1' f.21??? >fpaths.csv
echo seed,cases,U,W,C,R,WR,newOK,newAfter,hint,other >diagnosis.csv
cat d.21??? >>diagnosis.csv
python3 stats.py f
