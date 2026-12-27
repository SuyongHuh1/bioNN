#!/bin/bash
# Run from the bioF7L18R directory, leaving tracked outputs untouched.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
root=$(cd "$here/.." && pwd)
dest=$(mktemp -d)
echo "$dest"
cd "$dest"
ulimit -s 65536
for task in teacher noteacher; do
    mkdir "$task"
    g++ -std=c++17 -O2 -mavx2 -mno-fma -ffp-contract=off -fno-tree-vectorize -w "$root/bioF7L18/$task/run.cpp" -o "$task/run"
done
cp "$here/test.sh" .
python3 "$here/audit.py" "$root" > audit.log
diff -u "$here/audit.log" audit.log
for file in audit/*.csv; do diff -u "$here/$file" "$file"; done
python3 "$here/batch.py" > timing.log
bash "$here/compareK.sh" "$root"
bash "$here/base.sh"
diff -u "$here/audit/base_strict.txt" audit/base_strict.txt
diff -u "$here/audit/strict.txt" audit/strict.txt
python3 "$here/summary.py" --collect
for file in raw.csv summary.csv seeds.csv; do diff -u "$here/$file" "$file"; done

