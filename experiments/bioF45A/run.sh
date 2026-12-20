set -eu
g++ -O3 -std=c++17 -march=native timing.cpp -o timing
ids=()
for i in {0..7}; do ./timing "$i" & ids+=($!); done
for id in "${ids[@]}"; do wait "$id"; done
python analysis.py > results.txt
