#!/bin/bash
set -eu
python3 build.py
mkdir -p raw
for h in .18 .22 .26 .30; do ./local 1 200 1 1 "$h" >raw/dev$h.csv; done
python3 summary.py raw/dev*.csv > development.txt
for m in 0 1 2 3; do ./local 3001 1000 "$m" 1 .18 >raw/check$m.csv; done
./local 3001 1000 1 0 .18 >raw/check4.csv
python3 summary.py raw/check*.csv > results.txt
