set -eu
cd "$(dirname "$0")"
bash small.sh
bash deep.sh
g++ -O3 -std=c++17 free.cpp -o free
./free <tasks.in > free.csv
g++ -O3 -std=c++17 minimal.cpp -o minimal
for d in 8 12 20;do ./minimal $d > m$d.csv & done
wait
python summary.py >results.txt
