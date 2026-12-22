import numpy as np,os
w=os.environ.get('RAW','raw')
SS=range(90000,90032);pc=lambda x:bin(int(x)).count('1')*25
def load(S,fa,k,d):
    return [l.strip().split(',') for q in SS for l in open(f'{w}/{S}_{fa}_{k}_{d}_{q}.csv') if l[0]=='R'] if all(os.path.exists(f'{w}/{S}_{fa}_{k}_{d}_{q}.csv') for q in SS) else None
def seed(L,v): return {s:np.mean([x for l,x in zip(L,v) if l[1]==s]) for s in {l[1] for l in L}}
def diff(a,b,n):
    c=[s for s in a if s in b];d=np.array([a[s]-b[s] for s in c]);d=d[~np.isnan(d)];print('   ',n,len(d),'%.1f +- %.1f'%(d.mean(),3.5*d.std(ddof=1)/len(d)**.5))
base=None;print('SEQ')
for S,fa,d in ((512,0,1),(512,1,1),(1024,1,1),(1024,1,2),(2048,1,1),(2048,1,4)):
    L=load(S,fa,0,d)
    if L is None: continue
    A1=np.array([pc(l[3]) for l in L]);b0=np.array([pc(l[4]) for l in L]);A2=np.array([pc(l[9]) for l in L],float);B=np.array([pc(l[10]) for l in L]);m=(A1==100)&(b0<100)
    print(S,'fat' if fa else 'nofat','rate/',d,'starts',len(L),'A perfect',(A1==100).sum(),'| finA %.1f finB %.1f both %d of %d'%(A2[m].mean(),B[m].mean(),((A2==100)&(B==100)&m).sum(),m.sum()),'cells A %.0f overlap %.2f'%(np.mean([float(l[7]) for l in L]),np.mean([float(l[8]) for l in L])),'epochs A %.0f B %.0f writesB %.0f'%(np.mean([int(l[5]) for l in L]),np.mean([int(l[11]) for l in L]),np.mean([int(l[12])-int(l[6]) for l in L])))
    q=seed([l for l,k in zip(L,m) if k],A2[m])
    if (S,fa)==(512,1): base=q
    elif base: diff(q,base,'final A vs 512')
print('MIX');base=None
for S,fa,k,d in ((512,0,2,1),(512,1,2,1),(1024,1,2,2),(1024,1,2,1),(2048,1,2,4),(512,1,4,1),(1024,1,4,2),(2048,1,4,4)):
    L=load(S,fa,k,d)
    if L is None: continue
    M=np.array([[pc(x) for x in l[3:3+3*k]] for l in L]).reshape(len(L),3,k);p=(M==100).all(2)*100.
    print(S,'fat' if fa else 'nofat','k',k,'rate/',d,'n',len(L),'mean acc@32/256/end',M.mean((0,2)).round(1),'all perfect',(p/100).sum(0).astype(int),'epochs %.0f writes %.0f'%(np.mean([int(l[3+3*k]) for l in L]),np.mean([int(l[4+3*k]) for l in L])))
    q=seed(L,p[:,2])
    if (S,fa,k)==(512,1,2): base=q
    elif base and k==2: diff(q,base,'all perfect% vs 512 fat')
