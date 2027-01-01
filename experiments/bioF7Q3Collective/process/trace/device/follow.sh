set -eu
python3 follow.py
g++ -O3 -std=c++17 -DDIM=48 window.cpp -o window
pids=""
for i in 32901 32926 32951 32976;do
 ./window $i $((i+24)) 3 <../forget/cuts.txt >q$i 2>a$i &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat q32901 q32926 q32951 q32976 >window.csv
cat a32901 a32926 a32951 a32976 >alloc.csv
