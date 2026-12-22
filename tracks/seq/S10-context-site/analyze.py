import numpy as np,os
w=os.environ.get('RAW','raw');pc=lambda x:bin(int(x)).count('1')*25
P=[]
for S,Ds,n in ((512,(16,32,48,64,80),64),(2048,(32,48,64),32)):
    for D in Ds:
        fs=[f'{w}/{S}_{D}_{q}.csv' for q in range(95000,95000+n)]
        fs=[f for f in fs if os.path.exists(f)]
        L=[l.strip().split(',') for f in fs for l in open(f)]
        A=[l for l in L if l[0]=='A'];R=[l for l in L if l[0]=='R'];sk=sum(l[0]=='S' for l in L)
        print(S,'D',D,'files',len(fs),'skip',sk,'starts',len(A),'A perfect',sum(l[3]=='15' for l in A))
        g={}
        for l in R: g.setdefault((l[1],l[2]),{})[l[3]]=l
        g={k:v for k,v in g.items() if len(v)==2 and v['1'][4]!='15' and v['2'][4]!='15'}
        for a,nm in (('1','same '),('2','split')):
            x=[v[a] for v in g.values()];fa=np.array([pc(l[5]) for l in x]);mb=np.array([pc(l[6]) for l in x]);ov=np.array([float(l[7]) for l in x])
            print('  ',nm,'n',len(x),'overlap %.2f event %.2f A %.1f B %.1f both %d keptA %d epB %.0f W %.0f firstloss med %.0f never %d'%(ov.mean(),np.mean([float(l[8]) for l in x]),fa.mean(),mb.mean(),((fa==100)&(mb==100)).sum(),(fa==100).sum(),np.mean([int(l[9]) for l in x]),np.mean([int(l[10]) for l in x]),np.median([int(l[11]) if l[11]!='-1' else 99999 for l in x]),sum(l[11]=='-1' for l in x)))
            if a=='2': P+=[(o,p,q,S,D) for o,p,q in zip(ov,fa,mb)]
        sd=sorted({k[0] for k in g})
        for nm,h in (('A',lambda l:pc(l[5])),('B',lambda l:pc(l[6])),('both%',lambda l:100*(l[5]=='15'==l[6])),('overlap',lambda l:100*float(l[7]))):
            d=np.array([np.mean([h(v['2'])-h(v['1']) for k,v in g.items() if k[0]==s]) for s in sd]);print('     split-same',nm,len(d),'%.1f +- %.1f'%(d.mean(),3.5*d.std(ddof=1)/len(d)**.5))
P=np.array(P)
for lo,hi in ((0,.3),(.3,.4),(.4,.5),(.5,.6),(.6,.7),(.7,.8),(.8,1.01)):
    k=(P[:,0]>=lo)&(P[:,0]<hi)
    if k.sum(): print('split overlap',lo,hi,'n',k.sum(),'A %.1f B %.1f both %.0f%%'%(P[k,1].mean(),P[k,2].mean(),100*((P[k,1]==100)&(P[k,2]==100)).mean()))
