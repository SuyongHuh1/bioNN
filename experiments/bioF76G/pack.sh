#!/bin/bash
set -euo pipefail
set -C
for i in $(seq 47000 16 47176); do
  n="seeds-$i-$((i+15)).csv.gz"
  for j in $(seq "$i" "$((i+15))"); do cat "$j.csv"; done | gzip -9n > "$n"
  gzip -t "$n"
done
sha256sum seeds-*.csv.gz > raw.sha256
