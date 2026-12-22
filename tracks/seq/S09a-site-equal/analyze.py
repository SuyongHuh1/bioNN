import numpy as np,os
w=os.environ.get('RAW','raw');pc=lambda x:bin(int(x)).count('1')*25
allp=[]
for S,Ds,n in ((512,(0,-1,16,32,48,64,80,96,112),64),(2048,(0,32,64,96,112),32)):
    base=None
    for D in Ds:
        L=[];sk=0
        for q in range(94000,94000+n):
            for l in open(f'{w}/{S}_{D}_{q}.csv'):
                if l[0]=='R': L.append(l.strip().split(','))
                else: sk+=1
        if not L: print(S,D,'none',sk);continue
        A1=np.array([pc(l[3]) for l in L]);b0=np.array([pc(l[4]) for l in L]);A2=np.array([pc(l[9]) for l in L],float);B=np.array([pc(l[10]) for l in L],float);ov=np.array([float(l[8]) for l in L]);m=(A1==100)&(b0<100)
        both=(A2==100)&(B==100)&m
        print(S,'D',D,'starts',len(L),'skipseeds',sk,'Aperf',(A1==100).sum(),'n',m.sum(),'overlap %.2f (IQR %.2f-%.2f)'%(ov[m].mean(),*np.quantile(ov[m],[.25,.75])),'cellsA %.0f'%np.mean([float(l[7]) for l in L]),'finA %.1f finB %.1f both %d keptA %d'%(A2[m].mean(),B[m].mean(),both.sum(),((A2==100)&m).sum()),'epB %.0f wB %.0f'%(np.mean([int(l[11]) for l,k in zip(L,m) if k]),np.mean([int(l[12])-int(l[6]) for l,k in zip(L,m) if k])))
        sd=np.array([l[1] for l in L]);per={s:(A2[m&(sd==s)].mean(),B[m&(sd==s)].mean(),100*both[sd==s].mean()) for s in set(sd) if (m&(sd==s)).any()}
        if D==0: base=per
        else:
            c=[s for s in per if s in base]
            for k,nm in enumerate(('A','B','both%starts')):
                d=np.array([per[s][k]-base[s][k] for s in c]);print('     ',nm,len(d),'%.1f +- %.1f'%(d.mean(),3.5*d.std(ddof=1)/len(d)**.5),end='')
            print()
        if S==512: allp+=[(o,a,b,D) for o,a,b,k in zip(ov,A2,B,m) if k]
P=np.array(allp)
for lo,hi in ((0,.1),(.1,.2),(.2,.3),(.3,.4),(.4,.5),(.5,.6),(.6,.7),(.7,.8),(.8,.9),(.9,1.01)):
    k=(P[:,0]>=lo)&(P[:,0]<hi)
    if k.sum(): print('overlap',lo,hi,'n',k.sum(),'A %.1f B %.1f A kept %.0f%% both %.0f%%'%(P[k,1].mean(),P[k,2].mean(),100*(P[k,1]==100).mean(),100*((P[k,1]==100)&(P[k,2]==100)).mean()))
