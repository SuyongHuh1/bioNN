#!/bin/bash
set -euo pipefail
(cd .. && sha256sum -c bioF7L18R/sources.sha256)
d=$(mktemp -d)
for t in budget probe;do
 bash run.sh "$t" >"$d/$t" 2>"$d/$t.log" &
 pids+=($!)
done
for p in "${pids[@]}";do wait "$p";done
for s in {89030..89033};do
 grep -h "^[a-z]*,$s," "$d/budget" "$d/probe" |diff - "raw-$s.csv"
done
grep -h '^extra,' "$d/budget.log" "$d/probe.log" >"$d/extra.csv"
echo "$d"
if [[ -f extra.csv ]]; then diff extra.csv "$d/extra.csv";fi
python3 summary.py | diff - summary.txt
