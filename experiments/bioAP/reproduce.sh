set -eu
cd "$(dirname "$0")"
bash run.sh
bash ao.sh
bash swap.sh
python example.py
g++ -O3 -std=c++17 -march=native example.cpp -o example
./example 2321 1 12 16 2>example.csv
