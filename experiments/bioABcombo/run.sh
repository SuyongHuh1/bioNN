#!/bin/bash
set -eu
cd "$(dirname "$0")"
for name in small horizon deep audit; do
  g++ -O3 -march=native -std=c++17 "$name.cpp" -o "$name"
  pids=()
  for i in {0..7}; do ./"$name" "$i" & pids+=($!); done
  for pid in "${pids[@]}"; do wait "$pid"; done
done
python report.py >results.txt
