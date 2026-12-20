#!/bin/bash
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
pids=()
for i in {0..7}; do python reservoir.py "$i" & pids+=($!); done
for p in "${pids[@]}";do wait "$p";done
g++ -O3 -march=native -std=c++17 bridge.cpp -o bridge
./bridge >bridge.csv
python validate.py
g++ -O3 -march=native -std=c++17 val.cpp -o val
./val >val.csv
pids=()
for i in {0..7}; do python clamp.py "$i" & pids+=($!); done
for p in "${pids[@]}";do wait "$p";done
python summary.py >results.txt
