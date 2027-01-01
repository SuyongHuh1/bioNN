#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
case "${1:-}" in
 dev) lo=68001;num=4;;
 test) lo=68101;num=64;;
 *) echo 'bash run.sh dev|test [output dir]';exit 2;;
esac
mkdir -p "${2:-out}"
out=$(cd "${2:-out}" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
base=$(cd ../../.. && pwd)
for f in build.py archive/core.hpp local.cpp cells/analog/analog.cpp \
  process/trace/{allocation/test.cpp,abstractA/run.cpp,split/build.py,split/test.cpp,split/follow.py,capacity/build.py,capacity/run.cpp,wake/make.py,wake/wake.cpp,context/make.py,context/equal.cpp,selfselect/make.py,link/binding.hpp,device/device.cpp,online/device.hpp,online/run.cpp,trajectory/trial.cpp,forget/cuts.txt};do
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
 sha256sum ../../net.hpp capacity/scaled.hpp context/base.inc online/prior.inc online/device.hpp online/run.cpp > "$out/headers.txt"
 cd trajectory
 g++ -std=c++17 -O3 -DDIM=48 -Wall -Wextra -Wno-unused-parameter trial.cpp -o trial
 jobs=$((num<8?num:8))
 pids=()
 for ((j=0;j<jobs;j++));do
  ./trial $((lo+j*num/jobs)) $((lo+(j+1)*num/jobs-1)) < ../forget/cuts.txt > "$j.dat" &
  pids+=($!)
 done
 for pid in "${pids[@]}";do wait "$pid";done
 echo 'seed,task,arm,profile,d,n,i,pos,variant,active,miss,cmp,updates,clean,used,top,owner,slot,correct,request,first,seq3,last,full,teacher,mid,hamming' > "$out/$1.csv"
 cat *.dat >> "$out/$1.csv"
)
OPENBLAS_NUM_THREADS=1 python3 stats.py "$out" "$1"
(cd "$out" && sha256sum "$1.csv" "$1-seed.csv" "$1-results.csv" "$1-checks.txt" > "$1.sha256")
