"""48 fast cells that press on each other (about 9 stay on). A cell that wins moves its incoming ties toward whoever was on just before.
usage: compete.py FIRST_SEED N OUT.csv [workers]"""
import numpy as np, sys
from numba import njit
from multiprocessing import Pool
D=48; s,a,c,x,b,d=range(6); GA=6.
LS=(1,2,3,4,6,8,12,16)
def seq(world,k): return ([a],[c])[k] if world=='start' else ([a,c],[c,a])[k]
def walk(r,n,world,mode='dir',mid=(1,2,3)):
    o=[]
    while len(o)<n:
        k=int(r.integers(2)); L=int(r.choice(mid)); e={'swap':1-k,'loose':int(r.integers(2))}.get(mode,k)
        w=seq(world,k)+[x]*L+[(b,d)[e]]
        if mode=='shuf': w=[w[i] for i in r.permutation(len(w))]
        o+=w+[s]*(1+int(r.geometric(.5)))
    o=o[:n]
    if mode=='back': return o[::-1]
    return list(r.permutation(o)) if mode=='mess' else o
@njit(cache=True)
def fire(z,K):                       # cells press on each other through one shared inhibition until about K stay on; graded
    if K>=len(z): return np.minimum(np.maximum(z,0.),2.)
    q=np.sort(z); th=.5*(q[-K]+q[-K-1]); return np.minimum(np.maximum(2*(z-th),0.),1.)      # bounded gain: a small lead stays small
@njit(cache=True)
def step(z,u,G,y,leak,K,sig,h):
    S=y.sum(); z1=leak*z+u+(G@y)/(S+.5)-h+sig*np.random.standard_normal(len(z)); return z1,fire(z1,K)
@njit(cache=True)
def live(X,leak,c_,eta,etaF,G,h,frozen,K,sig,etaH,sd):
    np.random.seed(sd); D=X.shape[1]; G=G.copy(); h=h.copy(); F=np.zeros((D,D)); z=np.zeros(D); y=z.copy(); m=np.full(D,K/2/D); ub=np.full(D,.25)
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
                        for j in range(D): G[i,j]+=eta*y1[i]*(c_*GA*y[j]/S-G[i,j])
            for i in range(D): h[i]+=etaH*(y1[i]-K/2/D)       # a cell that wins too often tires
        y=y1; m+=(y-m)/256; ub+=(X[t]-ub)/256
    return G,h,F,m
def word(r,n): return (r.random((n,D))<.5)*.5
O=np.zeros((D,D))
def make(sd,world,G='own',leak=.5,c_=.5,K=9,n=12000,mode='dir',sig=.05,eta=.02,etaH=.002,etaR=.1):
    U=word(np.random.default_rng([sd,1]),6); q=np.random.default_rng([sd,2]); r=np.random.default_rng([sd,4])
    G0=q.random((D,D)); G0*=c_*GA/G0.sum(1,keepdims=True); h0=np.zeros(D)
    L=lambda V,mo:live(V[walk(q,n,world,mo)],.5,c_,eta,.1,G0,h0,False,K,sig,etaH,sd*7+1)[:2]
    if G=='none': M,h=O,h0
    elif G=='init': M,h=G0,live(U[walk(q,n,world)],leak,c_,0.,.1,G0,h0,False,K,sig,etaH,sd*7+1)[1]
    elif G=='twist': M,h=L(U,'dir'); p=q.permutation(D); M=M[p][:,p]
    elif G=='other': M,h=L(word(q,6),'dir')
    else: M,h=L(U,{'own':'dir'}.get(G,G))
    _,_,F,m=live(U[walk(r,n,world,mode)],leak,c_,0.,etaR,M,h,True,K,sig,0.,sd*7+2)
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

ARMS={'own':{},'off':{}}|{g:dict(G=g) for g in ('none','init','twist','other','shuf','mess','back','swap')}|{f'slow{l}':dict(G='none',leak=l) for l in (.6,.7,.75,.8,.85,.9)}|{'Fswap':dict(mode='swap'),'Floose':dict(mode='loose')}
def job(t):
    n,w,sig,i=t; return n,w,sig,i,test(make(i,w,sig=sig,**ARMS[n]),w,n=='off',i)
if __name__=='__main__':
    import csv
    lo,N=int(sys.argv[1]),int(sys.argv[2])
    T=[(n,w,.05,i) for i in range(lo,lo+N) for w in ('start','order') for n in ARMS]+[(n,'start',.1,i) for i in range(lo,lo+N) for n in ('own','mess','slow0.7','slow0.8','slow0.85')]
    with open(sys.argv[3],'w') as f, Pool(int(sys.argv[4]) if len(sys.argv)>4 else 2) as P:
        o=csv.writer(f); o.writerow(['arm','world','noise','seed']+[f'L{l}' for l in LS])
        for n,w,g,i,r in P.imap(job,T,8): o.writerow([n,w,g,i]+['%.5f'%v for v in r])
