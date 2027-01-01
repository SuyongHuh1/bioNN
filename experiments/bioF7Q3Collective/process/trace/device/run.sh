set -eu
stage=$1
if [ "$stage" = 1 ];then
 (cd ../split && python3 build.py && python3 follow.py)
 (cd ../capacity && python3 build.py)
 (cd ../wake && python3 make.py)
 (cd ../context && python3 make.py)
 (cd ../selfselect && python3 make.py)
 g++ -O3 -std=c++17 -DDIM=48 device.cpp -o device
fi
s=$((32601+100*stage))
pids=""
for k in 0 25 50 75;do
 ./device $((s+k)) $((s+k+24)) "$stage" "${2:-48}" <../forget/cuts.txt >p$stage.$k &
 pids="$pids $!"
done
for p in $pids;do wait "$p";done
cat p$stage.0 p$stage.25 p$stage.50 p$stage.75 >s$stage.csv
