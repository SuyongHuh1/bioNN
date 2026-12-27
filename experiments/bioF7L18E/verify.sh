#!/bin/bash
set -euo pipefail
(cd .. && sha256sum -c bioF7L18R/sources.sha256)
d=$(mktemp -d)
bash run.sh probe >"$d/probe.csv"
cat probe-*.csv |diff - "$d/probe.csv"
bash run.sh budget >"$d/budget.csv"
diff budget.csv "$d/budget.csv"
python3 summary.py
python3 extras.py
