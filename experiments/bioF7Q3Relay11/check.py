from analyze import read,avg,show,ci
from collections import defaultdict
for stage,N in [('dev',8),('new',16)]:
    d=defaultdict(list);s={};e={};mass=defaultdict(dict)
    for i,_,a,r,t,c,*v in read(stage+'E.csv'):
        if a=='T' and r=='40' and c=='0':e[i,t]=list(map(int,v))
    matches=0
    for i,_,a,*l in read(stage+'D.csv'):
        if a=='mass':
            r,*v=l
            d['mass',r].append(list(map(float,v)))
            mass[i][int(r)]=list(map(float,v))
        elif a=='trace':
            r,t,n,*v=l
            if int(n):d['trace',r,t].append([float(x)/int(n) for x in v])
        elif a=='probe':
            m,j,t,c,*v=l
            assert c=='0'
            v=list(map(int,v))
            if m=='1' and j=='0' and t in ('K','H'):
                assert e[i,t]==v
                matches+=1
            if v[0]:s[i,m,j,t]=100*v[1]/v[0]
        else:print('failure',i,a,l)
    assert matches==2*N
    print(stage,matches,'matched')
    for key,v in d.items():print(*key,len(v),show(avg(v)))
    for g in (0,2):
        print('6-40 total gain loss',show(avg([[sum(r[k] for a,r in b.items() if a>5) for k in [g,g+1]] for b in mass.values()])))
    print('mode cut task N hit delta')
    for m,j in sorted({(m,j) for i,m,j,t in s}):
        for task in ('K','H','same','diff'):
            ids=sorted({i for i,x,y,t in s if (x,y,t)==(m,j,task)})
            print(m,j,task,len(ids),show([sum(s[i,m,j,task] for i in ids)/len(ids)]),ci([s[i,m,j,task]-s[i,'1','0',task] for i in ids]))
