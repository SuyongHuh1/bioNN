#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ ${1:-} == build ]]; then
 (cd ../../.. && python3 build.py)
 (cd ../split && python3 build.py && python3 follow.py)
 (cd ../capacity && python3 build.py)
 (cd ../wake && python3 make.py)
 (cd ../context && python3 make.py)
 (cd ../selfselect && python3 make.py)
 sed '/^float dist(/,$d' ../device/device.cpp > prior.inc
 g++ -O3 -std=c++17 -DDIM=48 -Wall -Wextra -Wno-unused-parameter run.cpp -o run
 exit
fi
stage=$1
start=$((43001+stage*100))
count=64
out=s$stage
if [[ ${2:-} == dev ]]; then
 start=$((start-4)); count=4; out=dev$stage
fi
mkdir -p tmp
jobs=$((count<8?count:8))
pids=()
for ((k=0;k<jobs;k++)); do
 ./run "$stage" $((start+k*count/jobs)) $((start+(k+1)*count/jobs-1)) <../forget/cuts.txt >tmp/$out.$k 2>tmp/$out.p$k &
 pids+=("$!")
done
for p in "${pids[@]}"; do wait "$p"; done
echo 'seed,stage,hard,th,profile,arm,cap,d,L,n,i,snap,active,miss,reject,recycle,writes,changes,cmp,seen,used,top,id,live,unique,a,b,c,teacher,auto,legacy,end,walk,reset,rel,ok,damage,late' > "$out.csv"
cat tmp/$out.[0-7] >> "$out.csv"
if [[ "$out" == s3 ]]; then
 echo seed,i,path > paths.csv
 cat tmp/s3.p[0-7] >> paths.csv
fi
wc -l "$out.csv"
