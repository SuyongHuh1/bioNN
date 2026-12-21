#!/bin/bash
set -euo pipefail
set -C
ulimit -s 32768
echo '92a53ffeb00ea1e000db61609ba8f2e0a6ee25d952f812bc7bc3fefab3979b89  ../bioE0/learner.h' | sha256sum -c -
test ! -e run
g++ -O3 -std=c++17 run.cpp -o run
seq 63000 16 63112 | xargs -n1 -P8 bash -c 'set -eCo pipefail; ./run "$0" "$(($0+16))" | gzip -9n > "seeds-$0-$(($0+15)).csv.gz"'
sha256sum seeds-*.csv.gz >raw.sha256
