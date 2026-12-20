#!/bin/bash
set -euo pipefail
set -C
mkdir -p dev confirm
(cd ../bioF71A && sha256sum -c observations.sha256 >/dev/null)
g++ -std=c++17 -O3 exact.cpp -o exact
./exact 0 >dev/toy.csv
for s in 24000 24001; do ./exact "$s" < ../bioF71A/dev/"$s".frames >dev/"$s".csv; done
python check.py dev
sha256sum exact.cpp check.py run.sh plan.md ../bioE3/net.h ../bioF71A/{observations.sha256,stages.csv} >frozen.sha256
seq 25000 25031 | xargs -P8 -n1 bash -Cec './exact "$1" < ../bioF71A/confirm/"$1".frames >confirm/"$1".csv 2>confirm/"$1".err' _
python check.py confirm
