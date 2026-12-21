import sys,math,statistics as st
from collections import Counter,defaultdict

data=[[],[]]
checks=[Counter(),Counter()]
for line in sys.stdin:
    s,t,r,h,m,e,a,b,c,d,age=map(int,line.split())
    i=int(s>=61000)
    group='D' if m&~e else 'U' if m!=e else 'Z'
    checks[i][group]+=1
    checks[i][group+'H']+=b+c+d>=a
    if group!='Z' and b+c+d:
        data[i].append((s,group,(a,b,c,d),m.bit_count(),age/(b+c+d)))
assert checks==[dict(D=1422,U=1047,Z=12003,DH=1376,UH=976,ZH=11498),
                dict(D=2820,U=2222,Z=25060,DH=2747,UH=2110,ZH=24007)]

def compare(rows,extra,drop=None):
    cells=defaultdict(lambda: {'D':[],'U':[]})
    for s,g,key,count,age in rows:
        if s!=drop:
            cells[key+(count,) if extra else key][g].append((s,age))
    weights=0
    sums=Counter()
    support={'D':set(),'U':set()}
    counts=Counter()
    for cell in cells.values():
        w=min(map(len,cell.values()))
        if not w: continue
        weights+=w
        for g,v in cell.items():
            counts[g]+=len(v)
            support[g].update(s for s,x in v)
            sums[g]+=w*sum(x for s,x in v)/len(v)
    means=[sums[g]/weights for g in 'DU']
    return means[1]-means[0],means,weights,[(g,counts[g],len(support[g])) for g in 'DU']

for i,seeds in enumerate([range(60000,60128),[*range(61000,61128),*range(62000,62128)]]):
    print('sample',i,'C6',checks[i],'eligible',Counter(v[1] for v in data[i]))
    for extra in (False,True):
        delta,means,w,info=compare(data[i],extra)
        jack=[compare(data[i],extra,s)[0] for s in seeds]
        half=3.2*st.pstdev(jack)*math.sqrt(len(jack)-1)
        print('match_correct',extra,'events/seeds',info,'weight',w,'D U diff lo hi',
              *[round(x,6) for x in (*means,delta,delta-half,delta+half)])
