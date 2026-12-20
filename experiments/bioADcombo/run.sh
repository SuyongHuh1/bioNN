#!/bin/bash
set -eu
cd "$(dirname "$0")"
g++ -O3 -march=native -std=c++17 ad.cpp -o ad
pids=()
for i in {0..7}; do ./ad "$i" & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
python audit.py
g++ -O3 -march=native -std=c++17 probe.cpp -o probe
pids=()
for i in {0..7}; do ./probe "$i" & pids+=($!); done
for p in "${pids[@]}"; do wait "$p"; done
python report.py >results.txt
