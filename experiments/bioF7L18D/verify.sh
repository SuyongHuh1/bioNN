#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
d=$(mktemp -d)
echo "$d"
(cd .. && sha256sum -c bioF7L18R/sources.sha256)
g++ -O2 -std=c++17 -ffp-contract=off minimal.cpp -o "$d/min"
"$d/min"
bash run.sh "$d/plain"
python3 trace.py >"$d/trace.cpp"
SOURCE="$d/trace.cpp" bash run.sh "$d/trace"
for a in 'B 0.0.2' 'K 0.0.2' 'B 0.0.64' 'K 0.0.4'; do bash event.sh "$d/trace" $a; done
python3 replay.py >"$d/re.cpp"
SOURCE="$d/re.cpp" bash run.sh "$d/re"
python3 check.py "$d/plain" "$d/trace" "$d/re" >"$d/events.txt"
diff -u events.txt "$d/events.txt"
bash probe.sh >"$d/probe.csv" 2>"$d/onset.csv"
diff -u onset.csv "$d/onset.csv"
diff -u probe.csv "$d/probe.csv"
python3 probe.py
