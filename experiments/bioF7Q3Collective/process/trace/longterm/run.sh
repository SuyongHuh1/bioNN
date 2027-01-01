set -eu
cd "$(dirname "$0")"
python3 generate.py
g++ -std=c++17 -O3 main.cpp -o main
pids=""
for m in O 1 2 3 4;do
 ./main 20501 21000 paths "$m" <../forget/cuts.txt > p.$m &
 pids="$pids $!"
done
./main 20501 21000 mix O123 <../forget/cuts.txt >mix.csv &
pids="$pids $!"
for pid in $pids;do wait "$pid";done
awk 'FNR>1||NR==1' p.O p.1 p.2 p.3 p.4 >paths.csv
