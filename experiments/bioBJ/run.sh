set -eu
cd "$(dirname "$0")"
g++ -std=c++17 -O3 a.cpp -o a
g++ -std=c++17 -O3 b.cpp -o b
./a > a.csv
./b < tasks.in > b.csv
python report.py > results.txt
python diag.py > diag.txt
