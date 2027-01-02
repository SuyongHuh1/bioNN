import numpy as np, sys
from reading import walk,D,s,a,c,x,b,d
# every cell: charge z; line current I=M e. Rule: lines carry early what the cell will receive (drive now + gam * line current now) ; pre = the sender's deviation one step earlier
def live(U,seq,leak,gam,fb,eta,cap=3.,keep=0.):
    M=np.zeros((D,D)); z=np.zeros(D); m=np.zeros(D); ub=U.mean(0)*0+.25; p=np.zeros(D); Ip=np.zeros(D)
    for w in seq:
        e=z-m; I=M@e; u=U[w]-ub                        # I: brought now, before the input is known
        if 1:                                          # previous step's lines are corrected by what came (previous input u_prev is inside p's step)
            M+=eta*np.outer(up+gam*I-Ip,p)/(1+p@p) if seq is not None and live.k else 0
        live.k=1; up=u; p=e; Ip=I
        z=np.clip(leak*z+U[w]+fb*I,-cap,cap); m+=(z-m)/64; ub+=(U[w]-ub)/64
    return M,m,ub
def one(sd,mode='dir',leak=.5,gam=0.,fb=1.,eta=.1,n=6000,Ls=range(1,13),half=0,noise=0.,M2=None,ret=0):
    r=np.random.default_rng(sd); U=(r.random((6,D))<.5)*.5; live.k=0
    if ret: return live(U,walk(r,n,mode),leak,gam,fb,eta),U
    M,m,ub=live(U,walk(r,n,mode),leak,gam,fb,eta) if M2 is None else M2
    st=lambda z,u,f=fb:np.clip(leak*z+u+f*(M@(z-m)),-3,3)
    z0=m.copy()
    for _ in range(100): z0=st(z0,U[s])
    w=U[b]-U[d]; q=np.random.default_rng(sd+10**6); ok=[];off=[]
    for L in Ls:
        for store,f in ((ok,fb),(off,0.)):
            v=[]
            for k in (0,1):
                z=st(z0,U[(a,c)[k]])
                for _ in range(L): z=st(z,U[x]+noise*q.normal(size=D),f)
                v.append(w@(M@(z-m)))
            store.append(bool(v[0]>0 and v[1]<0))
    return ok,off,abs(np.linalg.eigvals(leak*np.eye(D)+fb*M)).max()
def show(S,N=32):
    for n,k in S.items():
        R=[one(i,**k) for i in range(N)]; f=lambda j:' '.join('%.2f'%v for v in np.mean([y[j] for y in R],0)); print(f'{n:22s} L1..12 {f(0)} | off {f(1)[:39]} rho %.2f'%np.mean([y[2] for y in R]),flush=True)
if __name__=='__main__':
    S={}
    for g in (0,.5,.8,.9): S[f'g{g} fb1']=dict(gam=g); S[f'g{g} fb.5']=dict(gam=g,fb=.5); S[f'g{g} fb0']=dict(gam=g,fb=0.)
    for l in (.7,.8,.9): S[f'slow{l} g0 fb0']=dict(leak=l,fb=0.)
    for m in ('shuf','loose','swap'): S[f'{m} g.8 fb.5']=dict(mode=m,gam=.8,fb=.5)
    show(S)
