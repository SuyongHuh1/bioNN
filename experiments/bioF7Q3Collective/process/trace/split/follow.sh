set -eu
python3 follow.py
g++ -O3 -std=c++17 f.cpp -o follow
pids=""
for m in 0 -2 -3 48;do
 for j in 0 1;do
 a=$((27001+j*250))
 ./follow "$m" "$a" $((a+249)) <../forget/cuts.txt >f.$m.$j &
 pids="$pids $!"
 done
done
for p in $pids;do wait "$p";done
cat f.0.[01] f.-2.[01] f.-3.[01] f.48.[01] >follow.csv
