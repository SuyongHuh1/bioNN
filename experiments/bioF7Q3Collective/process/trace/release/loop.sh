#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
name=loop-${1:-dev}
case "$name" in
loop-dev) lo=69301;num=4;;
loop-test) lo=69401;num=128;;
loop-check) lo=69401;num=1;;
*) exit 2;;
esac
mkdir -p "${2:-out}"
out=$(cd "${2:-out}" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
base=$(cd ../../.. && pwd)
for f in build.py archive/core.hpp local.cpp cells/analog/analog.cpp \
  process/trace/{allocation/test.cpp,abstractA/run.cpp,split/build.py,split/test.cpp,split/follow.py,capacity/build.py,capacity/run.cpp,wake/make.py,wake/wake.cpp,context/make.py,context/equal.cpp,selfselect/make.py,link/binding.hpp,device/device.cpp,online/device.hpp,online/run.cpp,release/release.cpp,release/loop.cpp,forget/cuts.txt};do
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
 sha256sum ../../net.hpp capacity/scaled.hpp context/base.inc online/prior.inc online/device.hpp online/run.cpp > "$out/$name-headers.txt"
 cd release
 sed '/^int main(/,$d' release.cpp > together.cpp
 cat loop.cpp >> together.cpp
 g++ -std=c++17 -O3 -DDIM=48 -Wall -Wextra -Wno-unused-parameter together.cpp -o trial
 jobs=$((num<8?num:8))
 pids=()
 for ((j=0;j<jobs;j++));do
  ./trial $((lo+j*num/jobs)) $((lo+(j+1)*num/jobs-1)) < ../forget/cuts.txt > "$j.dat" &
  pids+=($!)
 done
 for pid in "${pids[@]}";do wait "$pid";done
 echo 'seed,prior,age,L,j,loop,kind,mode,pre,hits,full,last,joint,swap,erase,changes,diff,distance,chosen,spared,old,gonly,priorG,opposite' > "$out/$name.csv"
 cat *.dat >> "$out/$name.csv"
)
if [[ "$name" == loop-check || "${RAW:-0}" == 1 ]]; then exit 0; fi
OPENBLAS_NUM_THREADS=1 python3 loop.py "$out" "$name"
(cd "$out" && sha256sum "$name.csv" "$name-seed.csv" "$name-results.csv" "$name-checks.txt" "$name-headers.txt" > "$name.sha256")
