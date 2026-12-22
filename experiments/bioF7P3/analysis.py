import csv,statistics as st
from pathlib import Path
from collections import Counter
assert Path('dev.csv').read_bytes()==Path('ref.csv').read_bytes()
arms=['W','L','T','M','Q']
seeds=range(104000,104064)
times=[0,16,64,128,256,512,1024]
x={}
for s in seeds:
    with open(f'raw/{s}.csv') as f:
        for n,a,p,t,*raw in csv.reader(f):
            k=s,a,int(p),int(t)
            assert int(n)==s and k not in x and a in arms
            v=list(map(int,raw));x[k]=v
            A,B,aa,bb,left,props,direct,queued,yes,no,expired,err=v
            assert all(0<=i<=4 for i in v[:4]) and min(v)>=0
            assert props==direct+queued and queued==left+yes+no+expired
            if not left or a=='Q':assert v[0:2]==v[2:4]
            if a in ('W','L'):assert queued==0
            if a in ('Q','T'):assert direct==0
assert len(x)==4480
cases={}
for s in seeds:
 for a in arms:
    assert x[s,a,0,0]==x[s,'W',0,0] and x[s,a,0,1024]==x[s,a,1,0]
    for p in [0,1]:
        for t,u in zip(times,times[1:]):
            assert all(i<=j for i,j in zip(x[s,a,p,t][5:],x[s,a,p,u][5:]))
    init=x[s,a,0,1024];early=x[s,a,1,16];v=x[s,a,1,1024]
    row=dict(seed=s,arm=a,A=25*init[0],loss16=25*(init[0]-early[0]),old=25*v[0],B=25*v[1],minimum=25*min(v[:2]),joint=int(min(v[:2])==4),visibleA=25*init[2],visibleMin=25*min(v[2:4]),visibleJoint=int(min(v[2:4])==4),pending=v[4],proposed=v[5],direct=v[6],queued=v[7],confirmed=v[8],rejected=v[9],expired=v[10],writes=v[6]+v[8],errors=v[11])
    cases[s,a]=row
with open('cases.csv','w') as f:
    w=csv.DictWriter(f,list(row));w.writeheader();w.writerows(cases.values())
for a in arms:
    g=[cases[s,a] for s in seeds]
    success=[r for r in g if r['A']==100]
    print(a,'n',len(g),'A4',len(success),'A4retained',sum(r['old']==100 for r in success),'joint',sum(r['joint'] for r in g),'livejoint',sum(r['visibleJoint'] for r in g))
    print(' '.join(k+'='+str(round(st.mean(r[k] for r in g),4)) for k in list(row)[2:]))
    print('min distribution',sorted(Counter(r['minimum'] for r in g).items()))
def test(a,b,k,cut=0):
    diff=[cases[s,a][k]-cases[s,b][k] for s in seeds]
    m=st.mean(diff);h=3.5*st.stdev(diff)/8;n=sum(v!=0 for v in diff)
    flag=0 if n<8 else int(m-h>cut)-int(m+h<cut)
    print('test',a,b,k,cut,n,*[round(v,6) for v in (m,m-h,m+h)],flag)
    return flag
flags=[test('M',b,k,c) for b in ['W','L'] for k,c in [('minimum',0),('A',-5),('B',-5)]]
print('M','reject' if -1 in flags else 'support' if min(flags)==1 else 'open')
test('T','Q','minimum');test('T','W','minimum')
for b in ['W','L','Q']:
    a='T' if b=='Q' else 'M'
    print(a,b,'largest loss/gain',min((cases[s,a]['minimum']-cases[s,b]['minimum'],s) for s in seeds),max((cases[s,a]['minimum']-cases[s,b]['minimum'],s) for s in seeds))
