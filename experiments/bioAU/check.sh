set -eu
cd "$(dirname "$0")"
python check.py
g++ -O3 -march=native -std=c++17 check.cpp -o check
for p in same split;do
 a=0
 if [ "$p" = split ];then a=1;fi
 pids=""
 for d in 1 4 8 12 20;do ./check "$d" "$a" > "$p$d.csv" & pids="$pids $!";done
 for pid in $pids;do wait "$pid";done
 python stats.py "$p" > "$p.txt"
done
