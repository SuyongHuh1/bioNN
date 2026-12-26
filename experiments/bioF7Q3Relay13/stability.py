from analyze import *
from itertools import combinations
def comparison(a):
    # a: repeats x rounds x items x features, disjoint balanced halves
    m=len(a)
    scores=[]
    for first in combinations(range(m),m//2):
        if 0 not in first:continue
        second=sorted(set(range(m))-set(first))
        x,y=[[geometry(v)[1] for v in a[list(idx)].mean(0)] for idx in (first,second)]
        w0=overlap(x[0],y[0]);w1=overlap(x[1],y[1])
        cross=(overlap(x[0],y[1])+overlap(x[1],y[0]))/2
        scores.append([w0,w1,cross,(w0+w1)/2-cross])
    return np.mean(scores,axis=0)
for block in [489,490]:
    rows=[]
    for i in range(block*1000,block*1000+16):
        X=np.fromfile(f'{i}.bin','u1',offset=(2*4+1)*192*96).reshape(128,2,5,192).astype(float)
        for tag,v in [('count',X.sum(2)),('time',X.reshape(128,2,-1))]:
            for t,z in [('K',v[:64].reshape(4,16,2,-1)),('H',v[64:].reshape(8,8,2,-1))]:
                vals=comparison(z.transpose(0,2,1,3))
                rows.append(dict(seed=i,feature=tag,group=t,**dict(zip(['within5','within40','across','gap'],vals))))
    save(f'stability{block}.csv',rows)
    for tag in ['count','time']:
        for t in ['K','H']:
            print(block,tag,t,*[k+' '+stats([r[k] for r in rows if r['feature']==tag and r['group']==t]) for k in ['within5','within40','across','gap']])
