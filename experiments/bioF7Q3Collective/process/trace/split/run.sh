set -eu
python3 build.py
g++ -std=c++17 -O3 test.cpp -o test
pids=""
for m in 0 -1 -2 6 12 24 48;do
 ./test "$m" 26501 27000 <../forget/cuts.txt >r.$m &
 pids="$pids $!"
done
for i in 23501 25501;do ./test 0 "$i" $((i+9)) <../forget/cuts.txt >v.$i;done
for p in $pids;do wait "$p";done
cat r.0 r.-1 r.-2 r.6 r.12 r.24 r.48 >raw.csv
