#!/bin/bash
set -eu
mkdir -p raw
python3 build.py
for dt in 20 200; do
 sed -e 's@/100);@/1000);@' -e 's@/40);@/400);@' -e "s/?20:1/?$dt:1/" local.cpp > slow.cpp
 g++ -O3 slow.cpp -o slow
 ./slow 4001 1000 1 1 .18 >raw/slow$dt.csv
done
python3 summary.py raw/slow20.csv raw/slow200.csv | awk 'NR==1 || $5==2' > slow.txt
