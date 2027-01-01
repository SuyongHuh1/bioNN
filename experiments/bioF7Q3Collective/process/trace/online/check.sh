#!/usr/bin/env bash
# Run after raw unpack or simulation. Check current compiler, original sources and data.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p tmp
bash run.sh build
for s in 1 2 3;do
 seed=$((43001+s*100))
 ./run "$s" "$seed" "$seed" <../forget/cuts.txt >tmp/single$s 2>tmp/p$s
 grep "^$seed," s$s.csv | cmp - tmp/single$s
 if [[ $s == 3 ]];then grep "^$seed," paths.csv | cmp - tmp/p$s; fi
done
g++ -O3 -std=c++17 -DDIM=48 phase.cpp -o phase
./phase 43401 43401 <../forget/cuts.txt >tmp/phase-first
grep '^43401,' phase.csv | cmp - tmp/phase-first
for s in 1 2 3; do
 cp s${s}_means.csv tmp/reference
 cp s${s}_ci.txt tmp/intervals
 python3 stats.py "$s"
 cmp "s${s}_means.csv" tmp/reference
 cmp "s${s}_ci.txt" tmp/intervals
done
python3 cue.py shift | cmp - cue.txt
python3 phase.py phase | cmp - phase.txt
for i in s1 s2 s3 cue shift phase budget compare; do sha256sum -c "$i.sha256";done
echo PASS
