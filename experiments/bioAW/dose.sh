set -eu
cd "$(dirname "$0")"
sed 's/{"jointgate","paired","shuffle","ungated"}/{"paired"}/;s/r<=64/r<=4096\/split/;s/r==64/r==4096\/split/g' aw.cpp > dose.cpp
g++ -O3 -march=native -std=c++17 dose.cpp -o dose
for d in 1 4 8 12 20; do
 (for k in 16 32 64;do ./dose "$d" "$k" > "dose_${d}_${k}.csv";done) &
done
wait
sed "s/r_\*/dose_*/;s/32000/4800/;s/a.epoch==64/a.epoch>0/;s/metrics/dosemetrics/" summary.py > dosesummary.py
python dosesummary.py
