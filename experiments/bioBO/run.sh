set -eu
cd "$(dirname "$0")"
g++ -std=c++17 -O3 -march=native main.cpp -o main
for d in 1 4 8 12 20;do ./main $d & done
wait
python report.py
