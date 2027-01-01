set -eu
g++ -O3 -std=c++17 paths.cpp -o paths
pids=""
for i in 16501 16626 16751 16876; do
 ./paths "$i" "$((i+124))" > part"$i" &
 pids="$pids $!"
done
for pid in $pids; do wait "$pid"; done
awk 'FNR>1||NR==1' part16501 part16626 part16751 part16876 >paths.csv
