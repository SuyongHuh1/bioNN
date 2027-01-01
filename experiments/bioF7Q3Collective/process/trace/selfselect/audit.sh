set -eu
python3 audit.py
g++ -O3 -std=c++17 -DDIM=48 audit.cpp -o audit
pids=""
for i in 32201 32226 32251 32276 32301 32326 32351 32376;do
 ./audit $i $((i+24)) <../forget/cuts.txt >a$i &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat a32201 a32226 a32251 a32276 >audit.csv
cat a32301 a32326 a32351 a32376 >check.csv
