set -eu
(cd ../split && python3 build.py && python3 follow.py)
(cd ../capacity && python3 build.py)
(cd ../wake && python3 make.py)
(cd ../context && python3 make.py)
python3 make.py
g++ -O3 -std=c++17 -DDIM=48 trial.cpp -o trial
pids=""
for i in 32201 32226 32251 32276;do
 ./trial $i $((i+24)) <../forget/cuts.txt >p$i &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat p32201 p32226 p32251 p32276 >raw.csv
