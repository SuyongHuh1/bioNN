set -eu
cd "$(dirname "$0")"
for src in sim follow change
do
 g++ -O3 -march=native -std=c++17 "$src.cpp" -o "$src"
done
./sim 200 20 0 7 0 > main.csv
./follow 220 20 0 7 1 > control.csv
./follow 220 20 12 7 1 > overlap.csv
./follow 220 20 0 5 2 > weak.csv
./follow 240 10 12 7 3 > noB.csv
./change > change.csv
python analysis.py
