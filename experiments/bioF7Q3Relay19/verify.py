"""Literal parallel tick check, independent of the event scheduler."""
from experiment import Race,task,st,csv
from memory import Memory
from random import Random

def write(net,rng,row,k,retries):
    a,g,((d,b),(end,y))=row
    v={}
    for dist,p in net.local[int(b)]:
        u=(1,str(p),0)
        v[p]=rng.randrange(k)-dist*k
        if net.port.get(p)==b:v[p]+=(3+dist)*k
        if (9,(2,y,0)) in net.edges.get(u,()):v[p]+=3*k
        if p in net.port:v[p]-=5*k
        if (d,u) in net.edges.get((0,str(1-int(g)),1),()):v[p]-=5*k
    for round_id in range(retries+1):
        fired=[]
        for _ in range(k if round_id else 3*k):
            for p in v:v[p]+=1
            fired=[p for p in v if v[p]>=2*k]
            if fired:break
        if round_id==retries:break
        # Each active pair senses other pairs, excluding its own pulse.
        again=[p for p in fired if any(q!=p for q in fired)]
        if not again:break
        v={p:2*k-rng.randrange(1,k+1) for p in again}
    for p in fired:
        net.port[p]=b
        Memory.learn(net,a,g,[(d,str(p)),(end,y)])

for k,n in [(16,2),(64,1)]:
    exact=collapsed=0
    for seed in range(498000,498016):
        a,b=Race(),Race()
        a.slots,a.retries=k,n
        rows=task(seed,'random')
        for i,row in enumerate(rows):
            if i%64==0:
                s=seed+(1+i//64)*100000
                a.rng.seed(s)
                rng=Random(s)
            a.learn(*row)
            write(b,rng,row,k,n)
            assert a.port==b.port and a.edges==b.edges
        for x,g,e in rows:
            y=a.recall(x,g)
            expected=[(t,l,z) for l,(t,z) in enumerate(e,1)]
            exact+=y==expected
            collapsed+=sorted(set(y))==expected
    print('matched writes',k,n,2048,'exact / duplicates collapsed',exact,collapsed)
data=list(csv.DictReader(open('retry.csv')))
for arm in ['64x1','16x2']:
    diff=[(int(a['total'])-int(b['total']))/1.28 for a,b in zip(
        [x for x in data if x['arm']==arm],[x for x in data if x['arm']=='0x0'])]
    print(arm,'paired pp SE',st.mean(diff),st.stdev(diff)/len(diff)**.5)
