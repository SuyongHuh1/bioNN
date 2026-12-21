#!/bin/bash
set -euo pipefail
set -C
ulimit -s 32768
g++ -O3 -std=c++17 -I../bioE3 run.cpp -o run
seq 58000 16 58112 | xargs -n1 -P8 bash -c 'set -eCo pipefail; for s in $(seq "$0" "$(($0+15))"); do ./run "$s" || exit 1; done | gzip -9n > "seeds-$0-$(($0+15)).csv.gz"'
sha256sum seeds-*.csv.gz > raw.sha256
