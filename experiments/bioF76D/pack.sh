#!/bin/bash
set -euo pipefail
set -C
for i in $(seq 44000 4 44060); do
  n="seeds-$i-$((i+3)).csv.gz"
  cat "$i.csv" "$((i+1)).csv" "$((i+2)).csv" "$((i+3)).csv" | gzip -9n > "$n"
  gzip -t "$n"
done
sha256sum seeds-*.csv.gz > raw.sha256
