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
    if K>=len(z): return z.copy()
    q=np.sort(z); th=.5*(q[-K]+q[-K-1]); y=np.maximum(z-th,0.); S=y.sum(); return y*(K/2/S) if S>1e-9 else y
@njit(cache=True)
def step(z,u,G,y,leak,K):
    z1=leak*z+u+G@y; return z1,fire(z1,K)
@njit(cache=True)
def live(X,leak,g,c_,eta,etaF,G,frozen,K,etaH):
    D=X.shape[1]; G=G.copy(); F=np.zeros((D,D)); z=np.zeros(D); y=z.copy(); m=np.full(D,K/2/D); ub=np.full(D,.25); yp=y.copy()
    for t in range(len(X)):
        e=y-m; n=1+(e@e); f=F@e; ef=etaF/(1+t*etaF/8)
        for i in range(D):
            A=ef*(X[t,i]-ub[i]-f[i])/n
            for j in range(D): F[i,j]+=A*e[j]
        z,y1=step(z,X[t],G,y,leak,K)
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
def make(sd,world,G='own',leak=.5,g=0.,c_=.4,K=12,n=12000,mode='dir'):
    U=word(np.random.default_rng([sd,1]),6); q=np.random.default_rng([sd,2]); r=np.random.default_rng([sd,4])
    L=lambda V,mo:live(V[walk(q,n,world,mo)],.5,g,c_,.05,.1,O,False,K,0.)[0]
    if G=='none': M=O
    elif G=='twist': M=L(U,'dir'); p=q.permutation(D); M=M[p][:,p]          # the same ties between other cells
    elif G=='other': M=L(word(q,6),'dir')
    else: M=L(U,{'own':'dir'}.get(G,G))
    _,F,m=live(U[walk(r,n,world,mode)],leak,g,c_,.1,.1,M,True,K,0.)
    return U,M,F,m,leak,K
def test(net,world,off=False,amp=0,q=None):
    U,G,F,m,leak,K=net; w=U[b]-U[d]; z=np.zeros(D);y=z.copy(); out=[]
    for _ in range(100): z,y=step(z,U[s],G,y,leak,K)
    for L in LS:
        ok=[]
        for k in (0,1):
            zz,yy=z,y
            for v in seq(world,k): zz,yy=step(zz,U[v],G,yy,leak,K)
            for i in range(L): zz,yy=step(zz,U[x],O if off else G,yy,leak,K)
            ok.append(((F@(yy-m))@w>0)==(k==0))
        out.append(np.mean(ok))
    return out
def job(t):
    n,w,k,i=t; k=dict(k); off=k.pop('off',0); return n,w,test(make(i,w,**k),w,off)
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
