#!/usr/bin/env bash
set -euo pipefail
python3 cue.py build
g++ -O3 -std=c++17 -DDIM=48 cue.cpp -o cue
head -1 s2.csv >cue.csv
./cue 2 43201 43264 <../forget/cuts.txt >>cue.csv
python3 cue.py build shift
g++ -O3 -std=c++17 -DDIM=48 shift.cpp -o shift
head -1 s2.csv >shift.csv
./shift 2 43201 43264 <../forget/cuts.txt >>shift.csv
python3 cue.py shift >cue.txt
cat cue.txt
