set -eu
(cd ../split && python3 build.py && python3 follow.py)
python3 build.py
g++ -O3 -std=c++17 test.cpp -o test
pids=""
for m in 24 36;do
 for j in 0 1 2 3;do
 a=$((29001+125*j))
 ./test "$m" "$a" $((a+124)) <../forget/cuts.txt >r.$m.$j &
 pids="$pids $!"
 done
done
for p in $pids;do wait "$p";done
cat r.24.? r.36.? >raw.csv
