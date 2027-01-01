set -eu
pids=""
while read -r t gain threshold;do
 ./paths 18001 18500 "$t" "$gain" "$threshold" >"p.$t" &
 pids="$pids $!"
done <config
g++ -O3 -std=c++17 mix.cpp -o mix
while read -r t gain threshold;do
 ./mix 18001 18500 "$gain" "$threshold" "$t" >"m.$t" &
 pids="$pids $!"
done <config
for pid in $pids;do wait "$pid";done
awk 'FNR>1||NR==1' p.H p.1 p.2 p.3 > paths.csv
awk 'FNR>1||NR==1' m.H m.1 m.2 m.3 > mix.csv
