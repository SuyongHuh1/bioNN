import numpy as np, sys
from numba import njit
from multiprocessing import Pool
D=48; s,a,c,x,b,d=range(6); LS=(1,2,3,4,6,8,12)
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
def step(z,u,G,y,leak,K,sig):
    z1=leak*z+u+G@y+sig*np.random.standard_normal(len(z)); return z1,fire(z1,K)
@njit(cache=True)
def live(X,leak,g,c_,eta,etaF,G,frozen,K,sig,sd):
    np.random.seed(sd)
    D=X.shape[1]; G=G.copy(); F=np.zeros((D,D)); z=np.zeros(D); y=z.copy(); m=np.full(D,K/2/D); ub=np.full(D,.25); yp=y.copy()
    for t in range(len(X)):
        e=y-m; n=1+(e@e); f=F@e; ef=etaF/(1+t*etaF/8)
        for i in range(D):
            A=ef*(X[t,i]-ub[i]-f[i])/n
            for j in range(D): F[i,j]+=A*e[j]
        z,y1=step(z,X[t],G,y,leak,K,sig)
        if not frozen:
            # tie j->i: j was on just before i is on now (c_), and both on now (g); total tie current is held by what the cell already receives
            pre=c_*y+g*y1; em=y1-m; I=G@y; nn=1+(y@y)
            for i in range(D):
                B=eta*(((g+c_)*em[i])-I[i])/nn if c_>0 else eta*(g*em[i]-I[i])/nn
                for j in range(D): G[i,j]+=B*(y[j])
        y=y1; m+=(y-m)/256; ub+=(X[t]-ub)/256
    return G,F,m
def word(r,n): return (r.random((n,D))<.5)*.5
O=np.zeros((D,D))
def make(sd,world,G='own',leak=.5,g=0.,c_=.4,K=12,n=12000,mode='dir',sig=.05):
    U=word(np.random.default_rng([sd,1]),6); q=np.random.default_rng([sd,2]); r=np.random.default_rng([sd,4])
    L=lambda V,mo:live(V[walk(q,n,world,mo)],.5,g,c_,.05,.1,O,False,K,sig,sd*7+1)[0]
    if G=='none': M=O
    elif G=='twist': M=L(U,'dir'); p=q.permutation(D); M=M[p][:,p]          # the same ties between other cells
    elif G=='other': M=L(word(q,6),'dir')
    else: M=L(U,{'own':'dir'}.get(G,G))
    _,F,m=live(U[walk(r,n,world,mode)],leak,g,c_,.1,.1,M,True,K,sig,sd*7+2)
    return U,M,F,m,leak,K,sig
@njit(cache=True)
def trial(U,G,Gm,F,m,w,leak,K,sig,pre,L,sd,R):
    np.random.seed(sd); ok=0
    for _ in range(R):
        z=np.zeros(U.shape[1]); y=z.copy()
        for _ in range(12): z,y=step(z,U[0],G,y,leak,K,sig)
        for v in pre: z,y=step(z,U[v],G,y,leak,K,sig)
        for _ in range(L): z,y=step(z,U[3],Gm,y,leak,K,sig)
        ok+=((F@(y-m))@w)>0
    return ok/R
def test(net,world,off=False,sd=0,R=24):
    U,G,F,m,leak,K,sig=net; w=U[b]-U[d]; out=[]
    for L in LS:
        p=[trial(U,G,O if off else G,F,m,w,leak,K,sig,np.array(seq(world,k)),L,sd*64+L*2+k,R) for k in (0,1)]; out.append((p[0]+1-p[1])/2)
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
    for K in (48,24,12,6):
        for c_ in (.4,.8): S[f'K{K} c{c_}']=dict(K=K,c_=c_); S[f'K{K} c{c_} mess']=dict(K=K,c_=c_,G='mess')
        for l in (.5,.8,.9): S[f'K{K} none {l}']=dict(K=K,G='none',leak=l)
    show(S)
