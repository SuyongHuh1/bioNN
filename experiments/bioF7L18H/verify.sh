#!/bin/bash
set -euo pipefail
(cd .. && sha256sum -c bioF7L18R/sources.sha256)
d=$(mktemp -d)
bash run.sh >"$d/run.csv"
for t in cross shadow; do grep "^$t," "$d/run.csv" | cmp - "$t.csv"; done
cp summary.py "$d"
# Use temporary copies for regeneration and resolve the original reference directory.
mkdir "$d/check"
ln -s "$(realpath ../bioF7L18G)" "$d/bioF7L18G"
python3 "$d/summary.py" | diff - summary.txt
(cd "$d/check" && python3 ../summary.py ../run.csv >summary.txt)
cmp events.csv "$d/check/events.csv"
cmp summary.txt "$d/check/summary.txt"
python3 exposure.py |diff - exposure.txt
