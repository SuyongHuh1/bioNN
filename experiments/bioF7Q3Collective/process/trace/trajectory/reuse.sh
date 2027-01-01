#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
lo=68201;num=64
mkdir -p "${1:-out}"
out=$(cd "${1:-out}" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
base=$(cd ../../.. && pwd)
for f in build.py archive/core.hpp local.cpp cells/analog/analog.cpp \
  process/trace/{allocation/test.cpp,abstractA/run.cpp,split/build.py,split/test.cpp,split/follow.py,capacity/build.py,capacity/run.cpp,wake/make.py,wake/wake.cpp,context/make.py,context/equal.cpp,selfselect/make.py,link/binding.hpp,device/device.cpp,online/device.hpp,online/run.cpp,trajectory/trial.cpp,trajectory/reuse.cpp,forget/cuts.txt};do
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
 (cd selfselect && python3 make.py)
 sed '/^float dist(/,$d' device/device.cpp > online/prior.inc
 sha256sum ../../net.hpp capacity/scaled.hpp context/base.inc online/prior.inc online/device.hpp online/run.cpp > "$out/reuse-headers.txt"
 cd trajectory
 sed '/^int main(/,$d' trial.cpp > combined.cpp
 cat reuse.cpp >>combined.cpp
 g++ -std=c++17 -O3 -DDIM=48 -Wall -Wextra -Wno-unused-parameter combined.cpp -o trial
 jobs=$((num<8?num:8))
 pids=()
 for ((j=0;j<jobs;j++));do
  ./trial $((lo+j*num/jobs)) $((lo+(j+1)*num/jobs-1)) < ../forget/cuts.txt > "$j.dat" &
  pids+=($!)
 done
 for pid in "${pids[@]}";do wait "$pid";done
 echo 'seed,arm,after,k,i,active,miss,assigned,slot,single,whole,last,both,pairs' > "$out/reuse.csv"
 cat *.dat >> "$out/reuse.csv"
)
OPENBLAS_NUM_THREADS=1 python3 reuse.py "$out"
(cd "$out" && sha256sum reuse.csv reuse-seed.csv reuse-results.csv reuse-checks.txt > reuse.sha256)
