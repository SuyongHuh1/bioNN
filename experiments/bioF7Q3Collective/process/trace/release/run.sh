#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
name=${1:-dev}
case "$name" in
dev) lo=69001;num=4;;
test) lo=69101;num=128;;
check) lo=69101;num=1;;
*) exit 2;;
esac
mkdir -p "${2:-out}"
out=$(cd "${2:-out}" && pwd)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
base=$(cd ../../.. && pwd)
for f in build.py archive/core.hpp local.cpp cells/analog/analog.cpp \
  process/trace/{allocation/test.cpp,abstractA/run.cpp,split/build.py,split/test.cpp,split/follow.py,capacity/build.py,capacity/run.cpp,wake/make.py,wake/wake.cpp,context/make.py,context/equal.cpp,selfselect/make.py,link/binding.hpp,device/device.cpp,online/device.hpp,online/run.cpp,release/release.cpp,forget/cuts.txt};do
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
 g++ -std=c++17 -O3 -DDIM=48 -Wall -Wextra -Wno-unused-parameter release.cpp -o trial
 jobs=$((num<8?num:8))
 pids=()
 for ((j=0;j<jobs;j++));do
  ./trial $((lo+j*num/jobs)) $((lo+(j+1)*num/jobs-1)) < ../forget/cuts.txt > "$j.dat" &
  pids+=($!)
 done
 for pid in "${pids[@]}";do wait "$pid";done
 echo 'seed,L,age,kind,n,mode,pre,f,old,hits,chain,end,clearF,swapF,dz,theory,sep,lost,hist2,direct,chosen,spared,paired,gpair,all,reverse,clearG,self,cross,bias,err,validNew' > "$out/$name.csv"
 cat *.dat >> "$out/$name.csv"
)
if [[ "$name" == check || "${RAW:-0}" == 1 ]]; then exit 0; fi
OPENBLAS_NUM_THREADS=1 python3 stats.py "$out" "$name"
(cd "$out" && sha256sum "$name.csv" "$name-seed.csv" "$name-results.csv" "$name-checks.txt" "$name-headers.txt" > "$name.sha256")
