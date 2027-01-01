#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "${1:-}" = unpack ]; then
 python3 pack.py unpack
 python3 stats.py
 python3 mixstats.py
else
 (cd .. && sh build.sh)
 python3 generate.py
 g++ -O3 -std=c++17 paths.cpp -o paths
 python3 dev.py >dev.txt
 sh validate.sh
 python3 ablate.py
 python3 follow.py
 python3 extend.py
fi
sha256sum -c hashes.txt
