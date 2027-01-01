#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
name=${1:-dev}
case "$name" in
dev) lo=68401;num=4;;
test) lo=68501;num=128;;
check) lo=68501;num=1;;
*) exit 2;;
esac
mkdir -p "${2:-out}"
out=$(cd "${2:-out}" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
base=$(cd ../../.. && pwd)
for f in build.py archive/core.hpp local.cpp cells/analog/analog.cpp \
  process/trace/{allocation/test.cpp,abstractA/run.cpp,split/build.py,split/test.cpp,split/follow.py,capacity/build.py,capacity/run.cpp,wake/make.py,wake/wake.cpp,context/make.py,context/equal.cpp,selfselect/make.py,link/binding.hpp,device/device.cpp,online/device.hpp,online/run.cpp,trajectory/trial.cpp,trajectory/reuse.cpp,trajectory/stream.cpp,common/common.cpp,forget/cuts.txt};do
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
 cd trajectory
 sed '/^int main(/,$d' trial.cpp > combined.cpp
 sed '/^void testComposition(/,$d' reuse.cpp >>combined.cpp
 sed '/^Totals phase(/,$d' stream.cpp >>combined.cpp
 cd ../common
 cat common.cpp >>../trajectory/combined.cpp
 cd ../trajectory
 g++ -std=c++17 -O3 -DDIM=48 -Wall -Wextra -Wno-unused-parameter combined.cpp -o trial
 jobs=$((num<8?num:8))
 pids=()
 for ((j=0;j<jobs;j++));do
  ./trial $((lo+j*num/jobs)) $((lo+(j+1)*num/jobs-1)) < ../forget/cuts.txt > "$j.dat" &
  pids+=($!)
 done
 for pid in "${pids[@]}";do wait "$pid";done
 echo 'seed,arm,phase,r,world,delay,id,slot,active,miss,records,keywrites,changes,heads,support,direct,gone,foreign,items,ok,borrow,skipped,teach,initial,first,latest,uv,hidden,branch,post,pcode,other,pre,fork,pair,through,chain,end,external' > "$out/$name.csv"
 cat *.dat >> "$out/$name.csv"
)
if [[ "$name" == check ]]; then exit 0; fi
OPENBLAS_NUM_THREADS=1 python3 stats.py "$out" "$name"
(cd "$out" && sha256sum "$name.csv" "$name-seed.csv" "$name-results.csv" "$name-checks.txt" "$name-headers.txt" > "$name.sha256")
