set -eu
(cd ../split && python3 build.py && python3 follow.py)
python3 build.py
for d in 48 96 192;do
 g++ -O3 -std=c++17 -DDIM=$d run.cpp -o run$d &
done
wait
for d in 48 96 192;do
 for i in 30851 30901;do
 ./run$d "$i" "$((i+49))" <../forget/cuts.txt >part$d.$i &
 done
done
wait
cat part{48,96,192}.{30851,30901} >raw.csv
