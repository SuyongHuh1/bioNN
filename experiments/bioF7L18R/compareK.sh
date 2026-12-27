#!/bin/bash
set -euo pipefail
root=$1
ulimit -s 65536
opts=(89032 DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 CAP 4096 TL 128 DEP 4 MD 5 NB 16 PG .001 RD 32 GP 24 END 46 PRT 1 CH 2)
g++ -std=c++17 -O3 -march=native -w "$root/bioF7K2/run.cpp" -o audit/K2native
./audit/K2native "${opts[@]}" > audit/native.txt &
pid=$!
./audit/K2 "${opts[@]}" > audit/strict.txt
wait "$pid"
diff -u noteacher/K-89032.txt audit/strict.txt

