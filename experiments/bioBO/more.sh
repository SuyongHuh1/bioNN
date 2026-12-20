set -eu
cd "$(dirname "$0")"
g++ -std=c++17 -O3 -march=native more.cpp -o more
for d in 1 4 8 12 20;do ./more $d & done
wait
python extra.py
