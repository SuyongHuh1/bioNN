#!/bin/bash
set -euo pipefail
ulimit -s 65536
d=$1
mkdir -p "$d"
python3 make.py >"$d/run.cpp"
g++ -std=c++17 -O2 -mavx2 -mno-fma -ffp-contract=off -fno-tree-vectorize -w -I../bioF7L18/noteacher "$d/run.cpp" -o "$d/run"
python3 jobs.py "$d"
