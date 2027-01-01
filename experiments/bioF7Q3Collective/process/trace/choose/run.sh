set -eu
if [ "$1" = dev ];then
 (cd ../split && python3 build.py && python3 follow.py)
 (cd ../reinstate && python3 build.py && python3 follow.py && python3 fast.py)
 python3 build.py
 g++ -I../reinstate -O3 -std=c++17 test.cpp -o test
 lo=30001;step=25
else
 lo=30101;step=125
fi
pids=""
for m in 24 36;do
 for j in 0 1 2 3;do
 a=$((lo+step*j))
 ./test "$m" "$a" $((a+step-1)) <../forget/cuts.txt >"$1.$m.$j" &
 pids="$pids $!"
 done
done
for p in $pids;do wait "$p";done
cat "$1".24.? "$1".36.? |sort -t, -k1,1n -k2,2n -k3,3n -k4,4n -k5,5n >"$1.csv"
