set -eu
sed 's/atoi(argv\[1\])==-3/atoi(argv[1])<0/;s/setMode(-2);mt19937/setMode(-2);for(int d=0;d<48;d++)route[d]=d< -atoi(argv[1]);mt19937/' f.cpp >ratio.cpp
g++ -O3 -std=c++17 ratio.cpp -o ratio
pids=""
for m in 0 -12 -24 -36;do
 for j in 0 1;do
 a=$((27501+j*250))
 ./ratio "$m" "$a" $((a+249)) <../forget/cuts.txt >t.$m.$j &
 pids="$pids $!"
 done
done
for p in $pids;do wait "$p";done
cat t.0.[01] t.-12.[01] t.-24.[01] t.-36.[01] >ratio.csv
