#!/bin/bash
set -eu
bash stress.sh
bash latch.sh
g++ -O3 -std=c++17 latch.cpp -o latch
./latch 7001 1000 1 1 .25 .30 > confirm.dat
awk '{s[$5]+=$10; a[$5]+=$14}END{for(i in s) print i,s[i],a[i]}' confirm.dat|sort -n > confirm.txt
for pre in '' l;do
 "./${pre}stress" 7001 1000 1 1 .25 .30 > "${pre}repeat.dat"
 awk '{p[$1]+=($3>0);s[$1]+=$4}END{for(i=1;i<=10;i++)print i,p[i],s[i]}' "${pre}repeat.dat" > "${pre}repeat.txt"
done
sha256sum stress.dat lstress.dat confirm.dat repeat.dat lrepeat.dat > extra.sha256
