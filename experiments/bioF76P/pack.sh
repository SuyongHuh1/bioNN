#!/bin/bash
set -euo pipefail
set -C
ulimit -s 32768
g++ -O3 -std=c++17 run.cpp -o run
export SHELLOPTS
seq 56000 16 56496 | xargs -n1 -P8 bash -c 'set -eCo pipefail; ./run "$0" "$(($0+16))" | gzip -9n > "seeds-$0-$(($0+15)).csv.gz"'
sha256sum seeds-*.csv.gz > raw.sha256
