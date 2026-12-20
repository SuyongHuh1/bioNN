#!/bin/bash
set -eu
cd "$(dirname "$0")"
g++ -std=c++17 -march=native -O3 ac.cpp -o ac
for i in {0..7}; do ./ac "$i" & done
wait
g++ -std=c++17 -O3 -march=native transfer.cpp -o transfer && ./transfer
python report.py >results.txt
