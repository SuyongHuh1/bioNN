#!/usr/bin/env bash
# Runs outside the tracked source tree, generating all inherited headers from source.
set -euo pipefail
cd "$(dirname "$0")"
case "${1:-}" in
 dev) lo=65001;hi=65008;;
 test) lo=66001;hi=66512;;
 *) echo 'bash run.sh dev|test [output directory]';exit 2;;
esac
mkdir -p "${2:-out}"
out=$(cd "${2:-out}" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
base=$(cd ../../.. && pwd)
for f in build.py archive/core.hpp local.cpp cells/analog/analog.cpp \
  process/trace/{allocation/test.cpp,abstractA/run.cpp,split/build.py,split/test.cpp,split/follow.py,capacity/build.py,capacity/run.cpp,wake/make.py,wake/wake.cpp,context/make.py,scope/scope.cpp};do
  mkdir -p "$tmp/$(dirname "$f")"
  cp "$base/$f" "$tmp/$f"
done
(
 cd "$tmp"
 python3 build.py
 cd process/trace
 (cd split && python3 build.py && python3 follow.py)
 (cd capacity && python3 build.py)
 (cd wake && python3 make.py)
 (cd context && python3 make.py)
 sha256sum ../../net.hpp capacity/scaled.hpp context/base.inc > "$out/headers.txt"
 cd scope
 g++ -std=c++17 -O3 -DDIM=48 -Wall -Wextra -Wno-unused-parameter scope.cpp -o scope
 ./scope "$lo" "$hi" > "$out/$1.csv"
)
OPENBLAS_NUM_THREADS=1 python3 stats.py "$out" "$1"
(cd "$out" && sha256sum "$1.csv" "$1-seed.csv" "$1-summary.csv" "$1-report.txt" > "$1.sha256")
