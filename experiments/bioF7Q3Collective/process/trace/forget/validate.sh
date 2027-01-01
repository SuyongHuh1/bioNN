set -eu
pids=""
for i in 18501 18601 18701 18801 18901; do
 ./forget "$i" "$((i+99))" <cuts.txt >"raw.$i" &
 pids="$pids $!"
done
for pid in $pids;do wait "$pid";done
awk 'FNR>1||NR==1' raw.18??? >raw.csv
