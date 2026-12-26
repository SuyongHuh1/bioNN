import csv,statistics as st
from pathlib import Path
def read(f):return list(csv.reader(Path(f).read_text().splitlines()))
def ci(v):
    m=st.mean(v);h=4.5*st.stdev(v)/len(v)**.5
    return f'{m:+.2f} [{m-h:+.2f},{m+h:+.2f}]'
def show(seq):return ' '.join(f'{x:.3f}' for x in seq)
def avg(rows):return [st.mean(x) for x in zip(*rows)]
def vals(data,a,c):
    def get(i,b,r,t):
        n,h,*_=data[i,a,b,str(r),t,str(c)]
        return h/n*100
    return [[get(i,'T',0,t) for t in 'WH']+[get(i,b,40,t) for b in 'TX' for t in 'WHQ']+[get(i,'T',5,t) for t in 'WH'] for i in sorted({i for i,x,*_ in data if x==a})]
target=[90,65,90,90,90,70,70,90]
for stage in ('dev','new'):
    data={};arms=[];N=8 if stage=='dev' else 16
    for a in ('E','B','C','D8','P','G'):
        path=Path(stage+a+'.csv')
        if not path.exists():continue
        rows=read(path)
        if any('burst' in r for r in rows):print(stage,a,'burst');continue
        assert len(rows)==32*N
        for i,x,b,r,t,c,*v in rows:
            assert x==a and int(v[0])==sum(map(int,v[1:]))
            data[i,a,b,r,t,c]=list(map(int,v))
        arms.append(a)
    if not arms:continue
    if stage=='dev':
        matches=0
        for i,_,tag,r,t,c,*v in read('../bioF7Q3Relay10/test487.csv'):
            if int(i)<487008 and tag=='F0' and r in ('5','40') and t!='J':
                assert data[i,'E','T',r,t,c]==list(map(int,v))
                matches+=1
        assert matches==128
        print('Relay10 matches',matches)
    for c in (0,1):
        print(stage,c,'W0 H0 TW TH TQ XW XH XQ W5 H5 | deficit | paired TW vs E')
        ref=vals(data,'E',c)
        for a in arms:
            v=vals(data,a,c);assert len(v)==N
            m=avg(v)
            print(a,show(m),'| %.3f'%sum(max(0,y-x) for x,y in zip(m,target)),'|',ci([x[2]-y[2] for x,y in zip(v,ref)]))
