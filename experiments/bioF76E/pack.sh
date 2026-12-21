#!/bin/bash
set -euo pipefail
set -C
for i in $(seq 45000 8 45152); do
  n="seeds-$i-$((i+7)).csv.gz"
  for j in $(seq "$i" "$((i+7))"); do cat "$j.csv"; done | gzip -9n > "$n"
  gzip -t "$n"
done
sha256sum seeds-*.csv.gz > raw.sha256
