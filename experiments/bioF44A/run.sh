set -eu
g++ -O3 -std=c++17 -march=native probe.cpp -o probe
pids=()
for i in {0..7}; do ./probe "$i" & pids+=($!); done
for i in "${pids[@]}"; do wait "$i"; done
python analysis.py > results.txt
