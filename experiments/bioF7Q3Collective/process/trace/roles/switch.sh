set -eu
python3 switch.py
g++ -std=c++17 -O3 switch.cpp -o change
pids=""
for p in A B C D E F;do
 for v in W X;do
    if [ "$v" = X ] && { [ "$p" = A ] || [ "$p" = B ]; };then continue;fi
    ./change "$p" 24 30851 31000 "$v" <../forget/cuts.txt >"$v.$p" &
    pids="$pids $!"
 done
done
for p in $pids;do wait "$p";done
cat W.? >switch.csv
cat X.? >exclude.csv
