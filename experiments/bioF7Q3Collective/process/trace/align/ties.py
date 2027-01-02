"""48 cells whose ties form from unlabeled experience. G: cells active together tie (flow inside). F: what each cell is about to receive.
usage: ties.py FIRST_SEED N [out.csv]"""
import numpy as np, sys
from numba import njit
from multiprocessing import Pool
D=48; s,a,c,x,b,d=range(6)     # hub, start 1, start 2, the same middle, end 1, end 2
@njit(cache=True,fastmath=False)
def live(X,leak,g,eta,etaF,G,frozen,cap):
    D=X.shape[1]; G=G.copy(); F=np.zeros((D,D)); z=np.full(D,.5); m=z.copy(); ub=np.full(D,.25); J=np.zeros(D); P=np.zeros(D)
    T=len(X)
    for t in range(T):
        n=1.; 
        for j in range(D): n+=(z[j]-m[j])**2
        ef=etaF/(1+t*etaF/8)                                  # contact stiffens with use
        for i in range(D):
            q=0.;p=0.
            for j in range(D): q+=G[i,j]*(z[j]-m[j]); p+=F[i,j]*(z[j]-m[j])
            J[i]=q; u=X[t,i]-ub[i]; A=ef*(u-p)/n; B=0. if frozen else eta*(g*(z[i]-m[i])-q)/n
            for j in range(D):
                e=z[j]-m[j]; F[i,j]+=A*e; G[i,j]+=B*e
        for i in range(D):
            z[i]=min(cap,max(-cap,leak*z[i]+X[t,i]+J[i]))
            m[i]+=(z[i]-m[i])/256; ub[i]+=(X[t,i]-ub[i])/256
    return G,F,m
def word(r,n=1): return (r.random((n,D))<.5)*.5
LS=(1,2,3,4,6,8,12,16)
def seq(world,k): return ([a],[c])[k] if world=='start' else ([a,c],[c,a])[k]
def walk(r,n,world,mode='dir',mid=(1,2,3)):
    o=[]
    while len(o)<n:
        k=int(r.integers(2)); L=int(r.choice(mid)); e={'dir':k,'swap':1-k,'loose':int(r.integers(2))}.get(mode,k)
        w=seq(world,k)+[x]*L+[(b,d)[e]]
        if mode=='shuf': w=[w[i] for i in r.permutation(len(w))]
        o+=w+[s]*(1+int(r.geometric(.5)))
    o=o[:n]
    return list(r.permutation(o)) if mode=='mess' else o       # mess: whole life in random order, only the counts stay
O=np.zeros((D,D))
def make(sd,world,G='own',leak=.5,g=.4,n=12000,mode='dir'):
    """G: which experience formed the ties. The expectation F is then learned on the true process (mode) with the ties frozen, for every arm alike."""
    U=word(np.random.default_rng([sd,1]),6); q=np.random.default_rng([sd,2]); r=np.random.default_rng([sd,4]); cap=4.
    L=lambda V,m:live(V[walk(q,n,world,m)],.5,g,.1,.1,O,False,cap)[0]
    if G=='none': M=O
    elif G=='twist': M=L(U,'dir'); Q=np.linalg.qr(q.normal(size=(D,D)))[0]; M=Q@M@Q.T
    elif G=='other': M=L(word(q,6),'dir')
    else: M=L(U,{'own':'dir'}.get(G,G))
    _,F,m=live(U[walk(r,n,world,mode)],leak,g,.1,.1,M,True,cap)
    return U,M,F,m,leak,cap
def test(net,sd,world,amp,off=False,trials=16):
    U,G,F,m,leak,cap=net; q=np.random.default_rng([sd,3]); w=U[b]-U[d]; Gm=O if off else G
    st=lambda z,u,G:np.clip(leak*z+u+(z-m)@G.T,-cap,cap); z0=m.copy()
    for _ in range(100): z0=st(z0,U[s],G)
    out=[]
    for L in LS:
        ok=[]
        for k in (0,1):
            z=z0
            for v in seq(world,k): z=st(z,U[v],G)
            z=np.repeat(z[None],trials,0)
            for i in range(L): z=st(z,(1-amp)*U[x]+amp*word(q,trials),Gm)
            ok.append(((((z-m)@F.T)@w)>0)==(k==0))
        out.append(np.mean(ok))
    return out
ARMS={'own':{},'off':{},'none':dict(G='none'),'twist':dict(G='twist'),'other':dict(G='other'),'shuf':dict(G='shuf'),'mess':dict(G='mess'),'Gswap':dict(G='swap'),'Fswap':dict(mode='swap'),'Floose':dict(mode='loose'),**{f'slow{l}':dict(G='none',leak=l) for l in (.7,.8,.85,.9,.95)}}
def job(t):
    n,w,i=t; net=make(i,w,**ARMS[n]); return n,w,i,[test(net,i,w,am,n=='off') for am in (0,.5)]
if __name__=='__main__':
    lo,N=int(sys.argv[1]),int(sys.argv[2])
    with Pool(2) as P: R=P.map(job,[(n,w,i) for w in ('start','order') for n in ARMS for i in range(lo,lo+N)],4)
    import csv
    if len(sys.argv)>3:
        f=csv.writer(open(sys.argv[3],'w')); f.writerow(['arm','world','seed','noise']+[f'L{l}' for l in LS])
        for n,w,i,r in R:
            for am,v in zip((0,.5),r): f.writerow([n,w,i,am]+['%.5f'%y for y in v])
    print('L',LS)
    for w in ('start','order'):
        for n in ARMS:
            A=np.mean([r for n_,w_,_,r in R if (n_,w_)==(n,w)],0); print(f'{w:6s}{n:8s}',' '.join('%.2f'%v for v in A[0]),'| .5 noise',' '.join('%.2f'%v for v in A[1]))
