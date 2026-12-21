#!/bin/bash
set -euo pipefail
set -C
ulimit -s 32768
sed -e 's/string("NOGD")/string("X")/' -e "s/arm!='N'/arm!='X'/" -e "s/arm=='G'/arm=='X'/" run.cpp >extra.cpp
g++ -O3 -std=c++17 -I../bioE0 extra.cpp -o extra
mkdir supplement
cd supplement
seq 59000 16 59112 | xargs -n1 -P8 bash -c 'set -eCo pipefail; ../extra "$0" "$(($0+16))" | gzip -9n > "seeds-$0-$(($0+15)).csv.gz"'
sha256sum seeds-*.csv.gz >raw.sha256
