#!/bin/bash
set -eu
cd "$(dirname "$0")"
function run_set(){
 g++ -O3 -march=native -std=c++17 "$1.cpp" -o "$1"
 pids=()
 for i in {0..7}; do ./"$1" "$i" & pids+=($!); done
 for p in "${pids[@]}";do wait "$p"; done
}
run_set paths
run_set assoc
python summary.py >results.txt
python diag.py
run_set diag
python probe.py >diagnosis.txt
