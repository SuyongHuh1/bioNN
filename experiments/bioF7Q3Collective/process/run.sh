#!/bin/bash
set -eu
cd "$(dirname "$0")"
(cd .. && python3 build.py)
python3 audit.py
python3 export.py
for p in test active branch export;do g++ -std=c++17 -O3 "$p.cpp" -o "$p";done
./test > scores.csv
./active >active.csv 2>sizes.csv
./branch >branch.csv
./export >weights.txt
python3 analyze.py
python3 active_stats.py
python3 loop.py >spice.txt
sha256sum scores.csv active.csv sizes.csv branch.csv weights.txt >hashes.txt
