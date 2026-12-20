set -eu
cd "$(dirname "$0")"
g++ -O3 -std=c++17 -march=native x.cpp -o x
./x > x.csv
python summary.py
python stress.py
bash synth.sh
