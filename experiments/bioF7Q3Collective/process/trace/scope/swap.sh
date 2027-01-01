#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p "${1:-out}"
out=$(cd "${1:-out}" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
base=$(cd ../../.. && pwd)
for f in build.py archive/core.hpp local.cpp cells/analog/analog.cpp \
  process/trace/{allocation/test.cpp,abstractA/run.cpp,split/build.py,split/test.cpp,split/follow.py,capacity/build.py,capacity/run.cpp,wake/make.py,wake/wake.cpp,context/make.py,scope/scope.cpp,scope/swap.cpp};do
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
 sha256sum ../../net.hpp capacity/scaled.hpp context/base.inc > "$out/swap-headers.txt"
 cd scope
 # Expose a factor in the input generator only. Never modify the inherited model.
 sed -e '/^void testR(/,$d' -e 's/World(int s,int sign,bool omit)/World(int s,int sign,bool omit,bool flip)/' \
   -e '/right\[k\]=1;/a\    if(flip) swap(right[B],right[C]);' scope.cpp > paired.cpp
 echo 'double shared(Analog&m,int i){float x[4];m.logits(i,G6,x);return x[2]-x[1];}' >> paired.cpp
 cat swap.cpp >> paired.cpp
 g++ -std=c++17 -O3 -DDIM=48 -Wall -Wextra -Wno-unused-parameter paired.cpp -o paired
 ./paired > "$out/swap.csv"
)
OPENBLAS_NUM_THREADS=1 python3 swap.py "$out"
(cd "$out" && sha256sum swap.csv swap-seed.csv swap-summary.csv swap-report.txt > swap.sha256)
