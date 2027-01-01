#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "${1:-}" = unpack ]; then
 python3 pack.py unpack
else
 (cd .. && sh build.sh)
 python3 generate.py
 sh paths.sh
 g++ -O3 -std=c++17 mix.cpp -o mix
 ./mix 16501 17000 >mix.csv
 python3 diagnostic.py
fi
python3 stats.py
python3 mixstats.py
sha256sum -c hashes.txt
