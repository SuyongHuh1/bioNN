#!/usr/bin/env bash
set -euo pipefail
ulimit -s 32768
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for i in 2 3 4; do
 (cd ../bioF7C$i && sha256sum -c raw.sha256 && python3 analysis.py > "$tmp/c$i")
done
g++ -O3 -std=c++17 replay.cpp -o "$tmp/run"
gzip -dc ../bioF7C2/seeds-*.csv.gz | tr ',' ' ' | "$tmp/run" > "$tmp/log"
awk '{print $4,$6,$7,$8,$9,$10}' "$tmp/log" | gzip -n > "$tmp/masks.gz"
MASKS="$tmp/masks.gz" python3 analysis.py | diff - summary.txt
