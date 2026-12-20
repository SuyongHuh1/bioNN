#!/bin/bash
set -eu
cd "$(dirname "$0")"
python build.py
function runShards(){
 g++ -O3 -march=native -std=c++17 "$1.cpp" -o "$1"
 pids=()
 for i in {0..7}; do ./"$1" "$i" & pids+=($!); done
 for p in "${pids[@]}"; do wait "$p"; done
}
runShards ae
runShards flow
awk -F, 'FNR>1 && $7==0 {print $1,$2,$4}' ad[0-7].csv >targets.csv
runShards wide
python extra.py
runShards ret
awk -F, 'FNR>1 && $7==0 {print $1,$2,$4,$5}' ad[0-7].csv >pairs.csv
python multi.py
runShards multi
python report.py >results.txt
python enumerate.py >>results.txt
