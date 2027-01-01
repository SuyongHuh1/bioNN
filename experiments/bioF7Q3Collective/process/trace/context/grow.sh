set -eu
(cd ../split && python3 build.py && python3 follow.py)
(cd ../capacity && python3 build.py)
(cd ../wake && python3 make.py)
python3 make.py
g++ -O3 -std=c++17 -DDIM=48 grow.cpp -o grow
pids=""
for i in 32101 32126 32151 32176;do
 ./grow $i $((i+24)) <../forget/cuts.txt >g$i &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat g32101 g32126 g32151 g32176 >growth.csv
