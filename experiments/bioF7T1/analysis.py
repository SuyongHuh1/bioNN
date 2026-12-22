from collections import defaultdict,Counter
from statistics import mean,stdev
from pathlib import Path
import csv,itertools
def read(path):
    with open(path) as f:
        return [list(map(int,r)) for r in csv.reader(f)]
ends={}
for s in range(101000,101032):
    ref=[r for r in read(f'../bioF7M7/raw/{s}.csv') if r[3]==2 and r[4]>=0]
    assert len(ref)==16 and read(f'raw/{s}.csv')==ref
    for a,b,c,_,l,x,y,*_ in ref:
        if l==4096:ends[a,b,c]=int(x==y==15)
print('M7 512/512',len(ends),sum(ends.values()))
names=['cell','cell_time','cell_match','edge','edge_time','edge_match','pair','pair_lag','pair_match']
data=defaultdict(dict)
with open('metrics.csv') as f:
    for r in csv.reader(f):
        s,t,a,l,i,j,p,q=map(int,r[:8])
        v=list(map(float,r[8:]))
        data[s,t,a,l][i,j,p,q]=[100*x/y if y else None for x,y in zip(v[::2],v[1::2])]
assert len(data)==256
results={}
with open('cases.csv','w') as f:
    w=csv.writer(f)
    w.writerow(['seed','type','rev','limit','success','feature','within','between','diff'])
    for key,grp in data.items():
        assert len(grp)==24
        for k,name in enumerate(names):
            if any(x[k] is None for x in grp.values()):continue
            def value(bits):
                sets=[[],[]]
                for (i,j,p,q),v in grp.items():
                    sets[p^q^bits[i]^bits[j]].append(v[k])
                return [sum(x)/12 for x in sets]
            inside,outside=value([0]*4)
            if name.endswith('match'):
                assert abs(sum(x-y for x,y in map(value,itertools.product([0,1],repeat=4))))<1e-8
            d=inside-outside
            w.writerow([*key,ends[key[:3]],name,inside,outside,d])
            results[key,name]=(inside,outside,d)
def show(m):
    blocks=defaultdict(list)
    for key,v in m.items():blocks[key[0]].append(v)
    x=[mean(v) for v in blocks.values()]
    if len(x)<2:return 'NA'
    h=3.5*stdev(x)/len(x)**.5
    a=mean(x)
    eligible=len(x)>=16 and sum(abs(v)>1e-10 for v in x)>=8
    return (len(m),len(x),round(a,5),round(a-h,5),round(a+h,5),'+' if eligible and a>h else '-' if eligible and a< -h else '?')
for name in names:
    ab=[]
    for l in (0,4096):
        g={k:results[(*k,l),name] for k in ends if ((*k,l),name) in results}
        ab.append(g)
        print(name,l,*[round(mean(v[j] for v in g.values()),4) for j in (0,1)] if g else [],show({k:v[2] for k,v in g.items()}))
    delta={k:ab[1][k][2]-ab[0][k][2] for k in ab[0].keys()&ab[1].keys()}
    print('change',show(delta))
    if name in ('edge_match','pair_match'):
        for ok in (0,1):
            sub=[(k,v) for k,v in delta.items() if ends[k]==ok]
            if sub:print('posthoc',ok,len(sub),mean(v for k,v in sub))
        if delta:print('min',min(delta.items(),key=lambda x:x[1]))
