set -eu
python3 ablate.py
g++ -O3 -std=c++17 ablate.cpp -o ablate
for v in W X;do
 ./ablate A 24 30851 31000 "$v" <../forget/cuts.txt >"restore$v.csv" &
 if [ "$v" = W ];then p1=$!;else p2=$!;fi
done
wait "$p1";wait "$p2"
