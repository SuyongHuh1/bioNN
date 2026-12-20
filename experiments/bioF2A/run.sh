#!/bin/bash
set -eu
cd "$(dirname "$0")"
g++ -O3 -march=native -std=c++17 f2.cpp -o f2
pids=()
for i in {0..7}; do ./f2 "$i" & pids+=($!);done
for p in "${pids[@]}"; do wait "$p"; done
python extend.py
for name in late abc;do
 g++ -O3 -march=native -std=gnu++17 "$name.cpp" -o "$name"
 pids=()
 for i in {0..7};do ./"$name" "$i" & pids+=($!);done
 for p in "${pids[@]}";do wait "$p";done
done
python state.py
g++ -O3 -march=native -std=gnu++17 state.cpp -o state
for i in {0..7};do ./state "$i";done
python summary.py >results.txt
python equal.py
g++ -O3 -march=native -std=gnu++17 equal.cpp -o equal
pids=()
for i in {0..7};do ./equal "$i" & pids+=($!); done
for p in "${pids[@]}";do wait "$p";done
python evaleq.py >equal.txt
