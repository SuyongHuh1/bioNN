import csv,statistics as st,itertools
from collect import jobs
mean=st.mean
data=list(csv.DictReader(open('raw.csv')))
groups={k:list(g) for k,g in itertools.groupby(data,lambda x:tuple(x[v] for v in ('seed','table','gap','arm')))}
assert list(groups)==jobs
rows=[]
for job,block in groups.items():
    seed,table,gap,arm=job
    long=gap=='18'
    fail=block[0]['r']=='burst'
    assert len(block)==(1 if fail else 80)
    z=dict(seed=seed,table=table,gap=gap,arm=arm,burst=int(fail))
    if fail:
        for k in ['acc','silent','wrong','tie','initial','trained','before','after','change','cut','replay','same','opposite','donor','contrast','opp_silent']:
            z[k]=0
        rows.append(z)
        continue
    for sym,name in zip('1s0t',['acc','silent','wrong','tie']):
        z[name]=1.25*sum(x['normal']==sym for x in block)
    assert sum(z[k] for k in ('acc','silent','wrong','tie'))==100
    for field,k in [('initial','before'),('trained','after')]:
        v={(int(x['r']),int(x['b']),int(x['a'])):int(x[field]) for x in block}
        assert len(v)==80 and all(0<=i<2**48 for i in v.values())
        z[field]=mean(i.bit_count() for i in v.values())
        dist=[[],[]]
        for (r,b,a),mask in v.items():
            for s in range(5):
                if s==r:continue
                for j in range(4):
                    dist[int(j==a)].append((mask^v[s,b,j]).bit_count())
        z[k]=100*(mean(dist[0])-mean(dist[1]))/48
    z['change']=z['after']-z['before']
    if long:
        same=[];opp=[];selfcheck=[]
        for x in block:
            a,b=int(x['a']),int(x['b'])
            assert all(x[k] in ('0','1','s','t') for k in ['cut','d0','d1','d2','d3'])
            for j in range(4):
                y=x['d'+str(j)]
                if j==a:selfcheck.append(y==x['normal'])
                elif table[4*a+b]==table[4*j+b]:same.append(y)
                else:opp.append(y)
        assert len(same)==80 and len(opp)==160
        z.update(cut=1.25*sum(x['cut']=='1' for x in block),replay=100*mean(selfcheck),
                 same=1.25*same.count('1'),opposite=.625*opp.count('1'),
                 donor=.625*opp.count('0'),opp_silent=.625*opp.count('s'))
        z['contrast']=z['same']-z['opposite']
    rows.append(z)
cols=list(dict.fromkeys(k for z in rows for k in z))
with open('cases.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=cols)
    w.writeheader();w.writerows(rows)
for gap,arm in itertools.product(['7','18'],'ACWD'):
    g=[x for x in rows if x['gap']==gap and x['arm']==arm]
    assert len(g)==16
    print(gap,arm,' '.join(f'{k}={mean(x[k] for x in g):.3f}' for k in cols[4:] if all(k in x for x in g)))
    if gap=='7':continue
    valid=not any(x['burst'] for x in g) and mean(x['replay'] for x in g)>=99
    passed=valid
    for k,lim in [('acc',60),('cut',55),('contrast',10),('donor',50),('change',1)]:
        v=[x[k] for x in g]
        m=mean(v);e=4.5*st.stdev(v)/4
        result='지지' if m-e>lim else '기각' if m+e<lim else '미결'
        passed &= result=='지지'
        print(f'{k} > {lim}  {m:.4f} [{m-e:.4f}, {m+e:.4f}] {result}')
    print('채택' if passed else '기전 판정 보류' if not valid else '미채택')
