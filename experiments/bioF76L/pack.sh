#!/bin/bash
set -euo pipefail
set -C
for i in $(seq 52000 8 52120); do
  n="seeds-$i-$((i+7)).csv.gz"
  for j in $(seq "$i" "$((i+7))"); do cat "$j.csv"; done | gzip -9n > "$n"
  gzip -t "$n"
done
sha256sum seeds-*.csv.gz > raw.sha256
