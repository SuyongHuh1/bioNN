set -eu
cd "$(dirname "$0")"
python3 generate.py
g++ -O3 -std=c++17 test.cpp -o test
pids=""
for m in O K A S T X F;do
 ./test 22001 22500 paths "$m" <../forget/cuts.txt > p.$m &
 pids="$pids $!"
done
./test 22001 22500 mix OKASTXF <../forget/cuts.txt >mix.csv &
pids="$pids $!"
for pid in $pids;do wait "$pid";done
awk 'FNR>1||NR==1' p.O p.K p.A p.S p.T p.X p.F >paths.csv
