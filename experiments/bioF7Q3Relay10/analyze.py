import csv,statistics as st
from pathlib import Path
def rows(path):
    return csv.reader(Path(path).read_text().splitlines())
def ci(x):
    m=st.mean(x);h=4.5*st.stdev(x)/len(x)**.5
    return f'{m:.5f} [{m-h:.5f},{m+h:.5f}]'
for group in (486,487):
    seeds=range(group*1000,group*1000+16)
    test={}
    for i,_,a,r,t,c,*v in rows(f'test{group}.csv'):
        v=list(map(int,v))
        assert v[0]==sum(v[1:])
        test[int(i),a,int(r),t,int(c)]=v
    assert len(test)==16*72
    if group==486:
        n=0
        for i,a,b,r,t,c,*v in rows('../bioF7Q3Relay8/raw.csv'):
            if a=='E' and b=='T' and r in ('5','40'):
                assert test[int(i),'F0',int(r),t,int(c)]==list(map(int,v))
                n+=1
        assert n==192
        print(n,'Relay8 matches')
    def val(i,a,t='K',c=0,r=40,k=1):
        if len(a)==1:return st.mean(val(i,a+d,t,c,r,k) for d in '01')
        v=test[i,a,r,t,c]
        return 100*v[k]/v[0]
    print('group',group)
    for c in (0,1):
        print('cont',c,'K H J Q K_wrong K_silent K_tie')
        for a in 'F F0 F1 M M0 M1 L L0 L1'.split():
            print(a,*[round(st.mean(val(i,a,t,c,40,k) for i in seeds),3) for t,k in [(t,1) for t in 'KHJQ']+[('K',k) for k in (2,3,4)]])
        for b in 'FL':
            print('M-'+b,ci([val(i,'M','K',c)-val(i,b,'K',c) for i in seeds]))
    trace={(int(i),int(r)):list(map(float,v)) for i,_,a,r,*v in rows(f'trace{group}.csv')}
    assert len(trace)==128
    def get(i,r):
        ab,sh,n,m,z,p,o,v,q,u,w=trace[i,r]
        return [val(i,'F0',t,0,r) for t in 'KH']+[ab,sh,m/n,z/n,p,q,o,u,v,w]
    print('F0 round K H absAB absShared meanE zeroFraction preTarget preOther omitTarget omitOther vTarget vOther')
    for r in range(5,41,5):
        print(r,*[f'{st.mean(x):.7g}' for x in zip(*(get(i,r) for i in seeds))])
    for k in [6,8,10]:
        def gap(i,r):return get(i,r)[k]-get(i,r)[k+1]
        print(['pre','omit','v'][(k-6)//2],'gap change',ci([gap(i,40)-gap(i,5) for i in seeds]))
    for k in (2,3):
        print('last/first',k,ci([get(i,40)[k]/get(i,5)[k] for i in seeds]))
    print('K change',ci([get(i,40)[0]-get(i,5)[0] for i in seeds]))
    print('F0 W H Q 5 and 40',*[round(st.mean(val(i,'F0',t,0,r) for i in seeds),3) for r in (5,40) for t in 'WHQ'])
