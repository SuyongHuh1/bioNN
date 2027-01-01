#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "${1:-}" = unpack ];then
 python3 pack.py unpack
else
 (cd .. && sh build.sh)
 python3 generate.py
 g++ -O3 -std=c++17 paths.cpp -o paths
 python3 dev.py >dev.txt
 sh validate.sh
 python3 probe.py
fi
python3 stats.py
python3 mixstats.py
sha256sum -c hashes.txt
