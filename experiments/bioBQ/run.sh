set -eu
cd "$(dirname "$0")"
g++ -std=c++17 -O3 -march=native bq.cpp -o bq
for i in {0..7};do ./bq $i & done
wait
python report.py
