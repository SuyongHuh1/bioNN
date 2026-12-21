#!/usr/bin/env bash
set -euo pipefail
ulimit -s 32768
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
g++ -O3 -std=c++17 replay.cpp -o "$tmp/run"
python3 extract.py | "$tmp/run" > "$tmp/events"
python3 analysis.py < "$tmp/events"
