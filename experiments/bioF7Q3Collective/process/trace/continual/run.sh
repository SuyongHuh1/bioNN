set -eu
cd "$(dirname "$0")"
g++ -std=c++17 -O3 stream.cpp -o stream
pids=""
for i in 19501 19601 19701 19801 19901;do
 ./stream "$i" "$((i+99))" paths HID <../forget/cuts.txt > p.$i &
 pids="$pids $!"
done
./stream 19501 20000 mix HID <../forget/cuts.txt > mix.csv &
pids="$pids $!"
for pid in $pids;do wait "$pid";done
awk 'FNR>1||NR==1' p.19??? > paths.csv
