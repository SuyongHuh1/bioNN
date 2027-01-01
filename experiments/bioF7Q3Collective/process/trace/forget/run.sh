#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ "${1:-}" = unpack ];then
 python3 pack.py unpack
else
 (cd .. && sh build.sh)
 g++ -O3 -std=c++17 forget.cpp -o forget
 g++ -O3 -std=c++17 follow.cpp -o follow
 ./forget > cuts.txt
 sh validate.sh
 ./follow 19001 19500 <cuts.txt >follow.csv
 g++ -O3 -std=c++17 mechanism.cpp -o mechanism
 ./mechanism <cuts.txt >mechanism.csv
 g++ -O3 -std=c++17 timing.cpp -o timing
 ./timing <cuts.txt >timing.csv
fi
python3 stats.py
python3 followstats.py
python3 mechanismstats.py
python3 timing.py
sha256sum -c hashes.txt
