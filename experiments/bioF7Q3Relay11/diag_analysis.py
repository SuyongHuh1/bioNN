from analyze import read,avg,show,ci
from collections import defaultdict
d=defaultdict(list);s={};e={}
for i,_,a,r,t,c,*v in read('devE.csv'):
    if a=='T' and r=='40' and c=='0':e[i,t]=list(map(int,v))
for i,_,a,*l in read('devD.csv'):
    if a=='mass':
        r,*v=l;d['mass',r].append(list(map(float,v)))
    elif a=='trace':
        r,t,n,*v=l;d['trace',r,t].append([float(x)/int(n) for x in v])
    elif a=='probe':
        m,j,t,c,*v=l
        assert c=='0'
        v=list(map(int,v))
        if m=='1' and j=='0' and t in ('K','H'):assert e[i,t]==v
        s[i,m,j,t]=100*v[1]/v[0]
    else:print('failure',i,a,l)
for key,v in d.items():
    assert len(v)==8
    print(*key,show(avg(v)))
print('mode cut N K H same diff | K delta')
for m,j in sorted({(m,j) for i,m,j,t in s}):
    ids=sorted({i for i,x,y,t in s if (x,y)==(m,j)})
    print(m,j,len(ids),show(avg([[s[i,m,j,t] for t in ('K','H','same','diff')] for i in ids])),ci([s[i,m,j,'K']-s[i,'1','0','K'] for i in ids]) if len(ids)==8 else 'incomplete')
