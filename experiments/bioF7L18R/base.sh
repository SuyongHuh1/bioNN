#!/bin/bash
set -euo pipefail
ulimit -s 65536
opts=(89030 DIR 1 WIDE 1 LO 0 HI 4 KEEP 0 RACE 1 RF .1 FAST 1 KT 8 CAP 4096 TL 128 DEP 4 MD 5 NB 16 PG .001 RD 32 GP 24 END 46)
./audit/K2native "${opts[@]}" > audit/base_native.txt &
pid=$!
./audit/K2 "${opts[@]}" > audit/base_strict.txt
wait "$pid"
diff -u noteacher/B-89030.txt audit/base_strict.txt
