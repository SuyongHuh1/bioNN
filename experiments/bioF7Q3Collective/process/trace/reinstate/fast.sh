set -eu
python3 fast.py
g++ -O3 -std=c++17 fast.cpp -o fast
pids=""
for m in 24 36;do
 for j in 0 1;do
 a=$((29501+250*j))
 ./fast "$m" "$a" $((a+249)) <../forget/cuts.txt >mini.$m.$j &
 pids="$pids $!"
 done
done
for p in $pids;do wait "$p";done
awk -F, '$4==8' follow.csv >expected
cat mini.24.? mini.36.? | cmp expected -
echo '8-read check passed'
