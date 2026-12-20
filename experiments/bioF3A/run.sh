#!/bin/bash
set -eu
cd "$(dirname "$0")"
g++ -O3 -std=c++17 -march=native f.cpp -o f
for range in '6000 6064' '7000 7256';do
 pids=()
 for i in {0..7};do ./f "$i" $range & pids+=($!);done
 for p in "${pids[@]}";do wait "$p";done
done
python report.py >results.txt
python extend.py
g++ -O3 -std=c++17 -march=native extra.cpp -o extra
pids=()
for i in {0..7}; do ./extra "$i" & pids+=($!);done
for p in "${pids[@]}";do wait "$p";done
python evaluate.py >extra.txt
python mix.py
g++ -O3 -std=c++17 -march=native mix.cpp -o mix
pids=()
for i in {0..7}; do ./mix "$i" & pids+=($!);done
for p in "${pids[@]}";do wait "$p";done
python mixreport.py >mix.txt
