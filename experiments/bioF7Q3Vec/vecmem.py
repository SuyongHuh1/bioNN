import sys; from pathlib import Path; HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
import numpy as np, relmap2 as R
V=4
def world(kind,r,A=240,G=32,lived=.5,noise=.1):
    if kind in('same','perm','none'): R.A,R.G,R.K=A,G,12; return R.world(kind,r,A,G,12,noise,lived)
    if kind=='face': Y=r.integers(V,size=(12,G))[r.integers(12,size=A)]; Z=r.integers(V,size=(12,G))[r.integers(12,size=A)]; h=r.permutation(G)[:G//2]; Y[:,h]=Z[:,h]
    if kind=='traits':            # no kinds at all: three hidden traits, each situation asks about one of them
        z=r.integers(V,size=(A,3)); j=r.integers(3,size=G); P=np.array([r.permutation(V) for _ in range(G)]); Y=P[np.arange(G)[None],z[:,j]]
    L=r.random((A,G))<lived; O=np.where(r.random((A,G))<noise,r.integers(V,size=(A,G)),Y); return Y,L,O
def vec(L,O,r,D=16,lr=.1,decay=.01,days=5,nights=4,init=.3):
    """cue vector u (its ties to D cells), cell words W. a contact moves by (what came - what was said) x (signal at its other end)"""
    A,G=L.shape; u=init*r.standard_normal((A,D)); W=init*r.standard_normal((G,V,D)); a,g=np.nonzero(L); o=r.permutation(len(a)); seen=[]
    for d in np.array_split(o,days):
        seen.extend(d)
        for _ in range(nights):
            for i in r.permutation(seen):
                x,h=a[i],g[i]; ua=u[x]; w=W[h]; s=w@ua; p=np.exp(s-s.max()); e=-p/p.sum(); e[O[x,h]]+=1
                du=e@w; W[h]+=lr*(e[:,None]*ua-decay*w); u[x]+=lr*(du-decay*ua)
    S=np.einsum('ad,gvd->agv',u,W); P=np.exp(S-S.max(2,keepdims=True)); P/=P.sum(2,keepdims=True); return P,u,W
def one(job):
    kind,seed,cfg,wk,ref=job; r=np.random.default_rng(seed); Y,L,O=world(kind,r,**wk); q=~L; out={}
    def put(n,P,c=None): s=(P>=0)&q; out[n]=(100*(P==Y)[q].mean(),100*s.sum()/q.sum(),100*(P==Y)[s].mean() if s.any() else np.nan)
    for n,c in cfg.items():
        P,_,_=vec(L,O,np.random.default_rng(seed+1),**c); b=P.argmax(2); put(n,b); put(n+' p>.7',np.where(P.max(2)>.7,b,-1))
    if ref:
        R.A,R.G,R.K=L.shape[0],L.shape[1],12
        for n,m,kw in (('one-number','fixed',{'th':3}),('remap','anchor',{'th':5,'how':'loo','prop':.65})):
            rr=np.random.default_rng(seed+1); N=R.Net(m,rr,wit=1.2,**kw); R.live(N,L,O,rr); put(n,N.read())
        put('search',R.search(L,O,r,0)); 
    return kind,out
def table(kinds,seeds,cfg,wk={},ref=False):
    from concurrent.futures import ProcessPoolExecutor
    import os
    with ProcessPoolExecutor(os.cpu_count()) as ex: return list(ex.map(one,[(k,s,cfg,wk,ref) for k in kinds for s in seeds]))
