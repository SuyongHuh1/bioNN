#!/usr/bin/env bash
set -euo pipefail
g++ -std=c++17 -O3 -DDIM=48 phase.cpp -o phase
for start in 43397 43401;do
 count=4; name=pilot
 if [[ $start == 43401 ]];then count=64; name=phase;fi
 jobs=$((count<8?count:8))
 for ((i=0;i<jobs;i++));do
   ./phase $((start+count*i/jobs)) $((start+count*(i+1)/jobs-1)) <../forget/cuts.txt >tmp/$name.$i &
   pids[$i]=$!
 done
 for p in "${pids[@]}";do wait "$p";done
 echo 'seed,i,j,L,offset,id,slot,route,rel' >$name.csv
 cat tmp/$name.[0-7] >>$name.csv
 python3 phase.py $name >$name.txt
 cat $name.txt
done
