set -eu
cd "$(dirname "$0")"
python extra.py
g++ -O3 -march=native -std=c++17 extra.cpp -o extra
for d in 4 8 12 20; do ./extra 1500 80 $d > extra$d.csv & done
wait
sed 's/(a.k==1)\&(a.ag==0)/(a.k==2)\&(a.ag==1)/' report.py > extra_report.py
python extra_report.py extra
