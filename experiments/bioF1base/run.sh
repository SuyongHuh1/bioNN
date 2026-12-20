#!/bin/bash
set -eu
cd "$(dirname "$0")"
g++ -O3 -march=native -std=gnu++17 f.cpp -o f
for r in '0 64' '1000 1128'; do
 pids=()
 for i in {0..7};do ./f "$i" $r & pids+=($!);done
 for p in "${pids[@]}";do wait "$p";done
done
python report.py >results.txt
g++ -O3 -march=native -std=gnu++17 probe.cpp -o probe
./probe
python review.py >diagnosis.txt
python matched.py
g++ -O3 -march=native -std=gnu++17 matched.cpp -o matched
./matched
python check.py >matched.txt
