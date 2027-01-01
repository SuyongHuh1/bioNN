set -eu
python3 direct.py
g++ -I../reinstate -O3 -std=c++17 direct.cpp -o direct
pids=""
for m in 24 36;do
 for j in 0 1 2 3;do
 a=$((30101+125*j))
 ./direct "$m" "$a" $((a+124)) <../forget/cuts.txt >c.$m.$j &
 pids="$pids $!"
 done
done
for p in $pids;do wait "$p";done
cat c.24.? c.36.? | sort -t, -k1,1n -k2,2n -k3,3n -k4,4n -k5,5n -k6,6n >direct.csv
python3 compare.py
