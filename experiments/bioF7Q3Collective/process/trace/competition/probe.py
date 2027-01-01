from pathlib import Path
import subprocess,csv
s=Path('paths.cpp').read_text()
s=s.replace('weakTail,weakLate','weakTail,weakLate,weakCommand').replace('wl=0','wl=0,wcmd=0').replace('bool failed=', 'bool follows=true;bool failed=').replace('if(j>=9)sustained','if(j>=9)follows&=q==target(j+1+shift);if(j>=9)sustained').replace('wt+=sustained','wcmd+=follows&&!kind;wt+=sustained').replace('<<wl<<',"<<wl<<','<<wcmd<<")
h=Path('model.hpp').read_text().replace('    char rule;', '    array<int,48> order{}; char rule;').replace('threshold(p){}','''threshold(p){
        iota(order.begin(),order.end(),0);
        int variant=atoi(getenv("GROUPSALT"));
        if(variant){mt19937 r(seed+variant*100000);shuffle(order.begin(),order.end(),r);}
    }''').replace('past[d]*h[g].R[v][d]','past[order[d]]*h[g].R[v][order[d]]')
Path('probe.cpp').write_text(s.replace('#include "model.hpp"',h))
subprocess.run(['g++','-O3','-std=c++17','probe.cpp','-o','probe'],check=True)
import os
with open('probe.txt','w') as f:
    print('shuffle mode ringWeakTail ringWeakCommand short120 shortTail shortLate long120 longTail longLate',file=f)
    for salt in range(4):
        for line in open('config'):
            t,g,p=line.split()
            if salt and t!='3':continue
            raw=subprocess.check_output(['./probe','18001','18500',t,g,p,'clean'],text=True,env={**os.environ,'GROUPSALT':str(salt)})
            rows=list(csv.DictReader(raw.splitlines()))
            assert len(rows)==1500
            def pct(k,key,n=1):return round(sum(int(r[key]) for r in rows if r['kind']==str(k))/(5*n),3)
            print(salt,t,pct(0,'weakTail',12),pct(0,'weakCommand',12),*[pct(k,key,n) for k in (1,2) for key,n in [('longRun',1),('tail',12 if k==1 else 18),('late',12 if k==1 else 18)]],file=f)
