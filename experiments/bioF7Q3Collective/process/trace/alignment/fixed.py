"""Freeze one mixture of the four analytic laws. No simulation results as inputs."""
import csv,math,sys
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
from exact import times,counts,aligned
b=Path(sys.argv[1]);out=b/'alignment'
out.mkdir(exist_ok=True,parents=True)
def masses():
    w=Counter()
    for grid in (False,True):
        denom=2*6**3 if grid else 3**8
        for jumps in (False,True):
            for r in range(6):
                for t,n in counts(grid,r%3).items():
                    for span,p in times(t,r,jumps):
                        w[t,span]+=F(n,24*denom)*p
    return w
def likelihood(span,z,direct):
    a,x,b,y=span
    e,f=z&1,z>>1
    if a==x or b==y:
        return F(int((a<x or not e) and (b<y or not f)),2**(int(a<x)+int(b<y)))
    return F(1,4)*(1+(1-2*e)*(1-2*f)*F(int(direct and aligned(span)),2**(x-a)))
def build():
    t0,t1=Counter(),Counter()
    mass=masses()
    for (t,v),w in mass.items():
        for z in range(4):
            for direct,r in enumerate((t0,t1)):
                r[t,z,aligned(v)]+=likelihood(v,z,direct)*w
    rows=[];code=[]
    for t in sorted({t for t,k in mass}):
        u,d=([c[t,z,False]+c[t,z,True] for z in range(4)] for c in [t0,t1])
        assert sum(u)==sum(d)>0 and min(u+d)>0
        pos=sum(t0[t,z,True] for z in range(4))
        score=[0.]
        for z in range(1,4):score.append(math.log(float(d[z]*sum(u[1:])/(u[z]*sum(d[1:])))))
        assert sum(float(p)*s for p,s in zip(u,score))<=1e-15
        assert sum(float(p)*s for p,s in zip(d,score))>=-1e-15
        for z in range(4):
            A=pos/sum(u)
            B=t0[t,z,True]/u[z]
            C=(t0[t,z,True]+2*t1[t,z,True])/(u[z]+2*d[z])
            q=max(-31,min(31,round(score[z]*32)))
            val=list(map(float,(A,B,C,score[z],q/32)))
            L,M,a=t
            code.append(f'  fixedCell[{L}][{M}][{a}][{z}]={{'+','.join(map(str,val)) + ',true};')
            rows.append([*t,z&1,z>>1,*val])
    assert len(rows)==112
    with (out/'table.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('L M a e f time blind post evidence small'.split());w.writerows(rows)
    return '''
struct Cell {double prior,blind,post,llr,small;bool valid;};
Cell fixedCell[7][7][3][4]{};
void tables(){
'''+'\n'.join(code)+'''
}
Cell cell(Pair v){
    auto b=fixedCell[v.L][v.M][v.a][int(v.e)+2*int(v.f)];
    assert(b.valid);return b;
}
'''
def patch(src,a,c):
    assert src.count(a)==1,a
    return src.replace(a,c)
# Reuse the same realized physical streams, G writes and success checks.
s=Path('device.hpp').read_text().replace('#pragma once','')
s=patch(s,'Known,Disabled','Known,Disabled,Blind,Posterior,Evidence,Small')
s=patch(s,'"oracle","off"','"oracle","off","blind","post","evidence","small"')
s=patch(s,'struct Synapse:Local',build()+'\nstruct Synapse:Local')
s=patch(s,'if(modeID==Known){','''if(modeID>=Blind){
                auto b=cell(v);
                if(modeID==Blind)s*=b.blind;
                if(modeID==Posterior)s*=b.post;
                if(modeID==Evidence)s=b.llr;
                if(modeID==Small)s=b.small;
            }else if(modeID==Known){''')
s+=Path('stream.hpp').read_text().split('#include "device.hpp"')[1]
s+=Path('detail.hpp').read_text()
s+=Path('align.cpp').read_text().split('#include "diagnose.hpp"')[1]
s=patch(s,'{Tag0,Phase,Charge,Third,Known,Disabled}','{Tag0,Phase,Blind,Posterior,Evidence,Small}')
s=patch(s,'for(int d:{0,1})','for(int d:{0})')
s=patch(s,'for(int gap:{-1,4,-2})','for(int gap:{-1})')
s=patch(s,'{audit::noBB,audit::noAA,audit::noBA,audit::noAB}','{audit::noBB}')
s=patch(s,'assert(argc==3);setup();','assert(argc==3);alignlab::tables();setup();')
(b/'ratebuild/fixed.cpp').write_text(s)
