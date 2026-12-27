#!/bin/bash
set -euo pipefail
here=$PWD
d=$(mktemp -d)
(cd .. && sha256sum -c bioF7L18R/sources.sha256)
bash run.sh >"$d/trace.csv"
(cd "$d" && sha256sum -c "$here/trace.sha256")
xz -dc trace.csv.xz |cmp - "$d/trace.csv"
mkdir "$d/check"
ln -s "$(realpath ../bioF7L18I)" "$d/bioF7L18I"
(cd "$d/check"; python3 "$here/extract.py" ../trace.csv; python3 "$here/summary.py" >summary.txt)
for f in events.csv points.csv summary.txt;do cmp "$f" "$d/check/$f";done
