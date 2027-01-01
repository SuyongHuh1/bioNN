#!/bin/bash
set -eu
# After observing 781/1000 trials with at least one pulse, repeat the
# same 2+2 exceptions, separated by 400 quiet ticks (no extra replay).
python3 - <<'PY'
s=open('cell.cpp').read()
a=s.index('    bool init=')
b=s.index('int main(')
s=s[:a]+"""
    for(int rep=1;rep<=10;rep++){
        int oldfires=base.fires;
        for(int j=0;j<12;j++)base.see((j%4<2?0:6)+j%2,6,2,(rep>1&&j==0)?400:1);
        for(int j=0;j<5;j++)base.rest();
        int ok=1;
        for(int i:{0,1,6,7})ok &= base.ask(i,6)==2;
        for(int i:{4,10})ok &= base.ask(i,6)==1;
        cout<<rep<<' '<<seed<<' '<<base.fires-oldfires<<' '<<ok<<'\\n';
    }
}
""" + s[b:]
open('stress.cpp','w').write(s)
PY
g++ -std=c++17 -O3 stress.cpp -o stress
./stress 6001 1000 1 1 .25 .30 >stress.dat
awk '{p[$1]+=$3>0?1:0;s[$1]+=$4}END{for(i=1;i<=10;i++)print i,p[i],s[i]}' stress.dat >stress.txt
