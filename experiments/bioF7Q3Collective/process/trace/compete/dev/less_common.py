import numpy as np, sys
from numba import njit
from multiprocessing import Pool
D=48; s,a,c,x,b,d=range(6); GA=6.
LS=(1,2,3,4,6,8,12)
def seq(world,k): return ([a],[c])[k] if world=='start' else ([a,c],[c,a])[k]
def walk(r,n,world,mode='dir',mid=(1,2,3)):
    o=[]
    while len(o)<n:
        k=int(r.integers(2)); L=int(r.choice(mid)); e={'swap':1-k,'loose':int(r.integers(2))}.get(mode,k)
        w=seq(world,k)+[x]*L+[(b,d)[e]]
        if mode=='shuf': w=[w[i] for i in r.permutation(len(w))]
        o+=w+[s]*(1+int(r.geometric(.5)))
    o=o[:n]; return list(r.permutation(o)) if mode=='mess' else o
@njit(cache=True)
def fire(z,K):                       # cells press on each other through one shared inhibition until about K stay on; graded
    if K>=len(z): return np.minimum(np.maximum(z,0.),2.)
    q=np.sort(z); th=.5*(q[-K]+q[-K-1]); return np.minimum(np.maximum(2*(z-th),0.),1.)      # bounded gain: a small lead stays small
@njit(cache=True)
def step(z,u,G,y,leak,K,sig,h):
    S=y.sum(); z1=leak*z+u+(G@y)/(S+.5)-h+sig*np.random.standard_normal(len(z)); return z1,fire(z1,K)
@njit(cache=True)
def live(X,leak,c_,eta,etaF,G,h,frozen,K,sig,etaH,dv,sd):
    np.random.seed(sd); D=X.shape[1]; G=G.copy(); h=h.copy(); F=np.zeros((D,D)); z=np.zeros(D); y=z.copy(); m=np.full(D,K/2/D); mm=m.copy(); ub=np.full(D,.25)
    for t in range(len(X)):
        e=y-m; n=1+(e@e); f=F@e; ef=etaF/(1+t*etaF/8)
        for i in range(D):
            A=ef*(X[t,i]-ub[i]-f[i])/n
            for j in range(D): F[i,j]+=A*e[j]
        z,y1=step(z,X[t],G,y,leak,K,sig,h)
        if not frozen:                       # a cell that just won moves its incoming ties toward whoever was on just before; each cell's total stays c_
            S=y.sum()
            if S>.5:
                for i in range(D):
                    if y1[i]>0:
                        for j in range(D): G[i,j]+=eta*y1[i]*(c_*GA*(y[j]-dv*mm[j])/S-G[i,j])
            for i in range(D): h[i]+=etaH*(y1[i]-K/2/D)       # a cell that wins too often tires
        mm+=(y-mm)/256; y=y1; m+=(y-m)/256; ub+=(X[t]-ub)/256
    return G,h,F,m
def word(r,n): return (r.random((n,D))<.5)*.5
O=np.zeros((D,D))
def make(sd,world,G='own',leak=.5,c_=.5,K=12,n=12000,mode='dir',sig=.05,eta=.02,etaH=.002,etaR=.1,dv=0.):
    U=word(np.random.default_rng([sd,1]),6); q=np.random.default_rng([sd,2]); r=np.random.default_rng([sd,4])
    G0=q.random((D,D)); G0*=c_*GA/G0.sum(1,keepdims=True); h0=np.zeros(D)
    L=lambda V,mo:live(V[walk(q,n,world,mo)],.5,c_,eta,.1,G0,h0,False,K,sig,etaH,dv,sd*7+1)[:2]
    if G=='none': M,h=O,h0
    elif G=='init': M,h=G0,live(U[walk(q,n,world)],leak,c_,0.,.1,G0,h0,False,K,sig,etaH,dv,sd*7+1)[1]
    elif G=='twist': M,h=L(U,'dir'); p=q.permutation(D); M=M[p][:,p]
    elif G=='other': M,h=L(word(q,6),'dir')
    else: M,h=L(U,{'own':'dir'}.get(G,G))
    _,_,F,m=live(U[walk(r,n,world,mode)],leak,c_,0.,etaR,M,h,True,K,sig,0.,0.,sd*7+2)
    return U,M,F,m,leak,K,sig,h
@njit(cache=True)
def trial(U,G,Gm,F,m,w,leak,K,sig,h,pre,L,sd,R):
    np.random.seed(sd); ok=0
    for _ in range(R):
        z=np.zeros(U.shape[1]); y=z.copy()
        for _ in range(12): z,y=step(z,U[0],G,y,leak,K,sig,h)
        for v in pre: z,y=step(z,U[v],G,y,leak,K,sig,h)
        for _ in range(L): z,y=step(z,U[3],Gm,y,leak,K,sig,h)
        ok+=((F@(y-m))@w)>0
    return ok/R
def test(net,world,off=False,sd=0,R=24):
    U,G,F,m,leak,K,sig,h=net; w=U[b]-U[d]; out=[]
    for L in LS:
        p=[trial(U,G,O if off else G,F,m,w,leak,K,sig,h,np.array(seq(world,k)),L,sd*64+L*2+k,R) for k in (0,1)]; out.append((p[0]+1-p[1])/2)
    return out
def job(t):
    n,w,k,i=t; k=dict(k); off=k.pop('off',0); return n,w,test(make(i,w,**k),w,off,i)
def show(S,N=32,worlds=('start','order'),lo=0):
    with Pool(2) as P: R=P.map(job,[(n,w,k,i) for w in worlds for n,k in S.items() for i in range(lo,lo+N)],4)
    print('L',LS)
    for w in worlds:
        for n in S: print(f'{w:6s}{n:16s}',' '.join('%.2f'%v for v in np.mean([r for n_,w_,r in R if (n_,w_)==(n,w)],0)))
if __name__=='__main__':
    S={}
    for K,c_,eta in ((6,.5,.02),(6,.5,.005),(9,.75,.005),(9,.5,.02),(12,.75,.005),(12,1.,.01)):
        for dv in (1.,2.):
            for g in ('own','mess'): S[f'K{K}c{c_}e{eta}d{dv} {g}']=dict(K=K,c_=c_,eta=eta,dv=dv,G=g)
    show(S,24)
