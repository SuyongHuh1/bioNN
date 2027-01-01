#!/bin/sh
set -eu
cd "$(dirname "$0")"
sh build.sh
for f in damage multi extra; do
    g++ -O3 -std=c++17 "$f.cpp" -o "$f"
done
./trace 16001 500 0 >raw.csv &
a=$!
./multi >multi.csv &
b=$!
./damage >damage.csv
./extra >extra.csv
wait "$a"
wait "$b"
python3 stats.py raw.csv >results.txt
python3 analysis.py
sha256sum -c hashes.txt
python3 rc.py >spice.txt
