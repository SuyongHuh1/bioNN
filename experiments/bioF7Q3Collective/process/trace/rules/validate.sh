set -eu
read e p <<VAL
$(tail -1 dev.txt)
VAL
g++ -O3 -std=c++17 mix.cpp -o mix
pids=""
for i in 17001 17126 17251 17376; do
 ./paths "$i" "$((i+124))" ABCD "$e" "$p" > path"$i" &
 pids="$pids $!"
 ./mix "$i" "$((i+124))" "$e" "$p" > mix"$i" &
 pids="$pids $!"
done
for pid in $pids; do wait "$pid"; done
awk 'FNR>1||NR==1' path17??? > paths.csv
awk 'FNR>1||NR==1' mix17??? > mix.csv
python3 stats.py
python3 mixstats.py
