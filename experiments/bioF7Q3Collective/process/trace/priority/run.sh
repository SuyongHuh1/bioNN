set -eu
(cd ../split && python3 build.py && python3 follow.py)
python3 build.py
g++ -O3 -std=c++17 test.cpp -o test
pids=""
for m in 0 -2 48 -12 -24 -36;do
 for a in 0 1 2;do
 if [ "$m" -le -10 ] && [ "$a" != 0 ];then continue;fi
 ./test "$m" "$a" 28001 28500 <../forget/cuts.txt >b.$m.$a &
 pids="$pids $!"
 done
done
for p in $pids;do wait "$p";done
cat b.0.? b.-2.? b.48.? b.-12.0 b.-24.0 b.-36.0 >raw.csv
