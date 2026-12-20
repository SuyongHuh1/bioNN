set -eu
g++ -O3 -std=c++17 -march=native random.cpp -o random
pids=()
for i in {0..7}; do ./random "$i" & pids+=($!); done
for i in "${pids[@]}"; do wait "$i"; done
python rand_analysis.py > rand_results.txt
