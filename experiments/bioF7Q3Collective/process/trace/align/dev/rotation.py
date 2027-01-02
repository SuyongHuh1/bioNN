import numpy as np, sys
D=48; I=np.eye(D); Z=np.zeros((D,D))
def walk(r,n,mode):
    o=[]
    while len(o)<n:
        if mode=='both': o+=[int(r.integers(1,3)),0]
        elif mode=='mix': o+=([1,2,0] if r.random()<.5 else [2,1,0])
        elif mode=='rev': o+=[2,1,0]
        else: o+=[1,2,0]                     # 'dir' and its shuffle
        o+=[0]*int(r.geometric(.5)-1)
    o=o[:n]
    return list(r.permutation(o)) if mode=='shuf' else o
def form(U,seq,g,c,eta=.5,cap=4.,leak=.5):
    M=np.zeros((D,D)); z=np.zeros(D); mu=np.zeros(D); p=np.zeros(D)
    for x in seq:
        e=z-mu
        # terminal j->i: together now (g), j-before-i minus i-before-j (c), minus what my lines already bring
        M+=eta*(np.outer(g*e+c*e-M@p,p)*0+np.outer(g*e-M@e,e)+c*(np.outer(e,p)-np.outer(p,e)))/(1+e@e)
        z1=np.clip(leak*z+M@e+U[x],-cap,cap); mu+=(z1-mu)/64; p=e; z=z1
    return M,mu
def learn(F,y,n,r):
    w=np.zeros(F.shape[1]+1); H=np.c_[F,np.ones(len(F))]
    for _ in range(n):
        for i in r.permutation(len(F)): w+=.5*(y[i]-w@H[i])*H[i]/(1+H[i]@H[i])
    return w
def ev(s,mode,g,c,twist=0,other=0,leak=.5,n=3000,lag=(0,2,4),T=33):
    r=np.random.default_rng(s); U=(r.random((3,D))<.5)*.5; q=np.random.default_rng(s+10**6)
    V=np.r_[U[:1],(q.random((2,D))<.5)*.5] if other else U
    if mode=='none': M=Z; mu=U[0]/(1-leak)
    else: M,mu=form(V,walk(q,n,mode),g,c)
    if twist: Q=np.linalg.qr(q.normal(size=(D,D)))[0]; M=Q@M@Q.T
    if mode=='none': start=mu
    else:
        start=mu.copy()
        for _ in range(200): start=leak*start+M@(start-mu)+U[0]      # rest at the hub
    def run(w):
        z=start
        for x in w: z=leak*z+M@(z-mu)+U[x]
        return z-start
    A=lambda p,d:run([1 if p[0]=='A' else 2,0,1 if p[1]=='A' else 2]+[0]*(1+d)); S=np.linalg.norm
    F=np.array([A(p,d) for d in lag for p in ('AB','BA')]); w=learn(F,np.array([1,-1.]*len(lag)),800,q)
    R=lambda h:w[:-1]@h+w[-1]; ok=[R(A('AB',d))>0>R(A('BA',d)) for d in range(T)]
    mid=[]
    for W in (('AA','BA','AB'),('BB','BA','AB'),):pass
    P={p:run([1 if c_=='A' else 2 for c_ in p]+[0,0]) for p in ('AA','AB','BA','BB')}
    for om in P:
        W=[p for p in P if p!=om]; 
        for m in W:                            # one of three histories against the other two, each in turn
            y=np.array([1. if p==m else -1. for p in W]); v=learn(np.array([P[p] for p in W]),y,800,q); mid.append(all((v[:-1]@P[p]+v[-1]>0)==(p==m) for p in W))
    ev_=np.linalg.eigvals(leak*I+M)
    return ok,np.mean(mid),abs(ev_).max(),abs(ev_.imag).max(),S((M-M.T)/2)/(S(M)+1e-9)
def show(S,N=32,T=(0,1,3,5,6,7,8,9,12,16,24,32)):
    for n,a in S.items():
        R=[ev(s,**a) for s in range(N)]; O=np.mean([x[0] for x in R],0)
        print(f'{n:22s}',' '.join(f'{d}:{O[d]:.2f}' for d in T),'| mid %.2f rho %.2f im %.2f anti %.2f'%tuple(np.mean([x[i] for x in R]) for i in (1,2,3,4)),flush=True)
if __name__=='__main__':
    k=lambda *a,**q:dict(zip(('mode','g','c'),a))|q
    S={'L':k('none',0,0),'slow .7':k('none',0,0,leak=.7),'slow .9':k('none',0,0,leak=.9)}
    for c in (0,.1,.2,.3): 
        for m in ('dir','rev','mix','shuf','both'): S[f'{m} g.4 c{c}']=k(m,.4,c)
    S['twist dir c.2']=k('dir',.4,.2,twist=1); S['other dir c.2']=k('dir',.4,.2,other=1)
    show(S)
