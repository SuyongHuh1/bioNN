set -eu
g++ -O3 -std=c++17 -march=native exclude.cpp -o exclude
pids=()
for i in {0..7}; do ./exclude "$i" & pids+=($!); done
for i in "${pids[@]}"; do wait "$i"; done
python ex_analysis.py > ex_results.txt
