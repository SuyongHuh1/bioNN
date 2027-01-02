import numpy as np, sys
D=48; s,a,c,x,b,d=range(6)
# process: hub, start (a or c), the same middle x repeated, end (b after a, d after c), hub
def walk(r,n,mode,mid=(1,2,3)):
    o=[]
    while len(o)<n:
        k=int(r.integers(2)); L=int(r.choice(mid)); e=k
        if mode=='swap': e=1-k
        if mode=='loose': e=int(r.integers(2))
        w=[(a,c)[k]]+[x]*L+[(b,d)[e]]
        if mode=='shuf': w=[w[i] for i in r.permutation(len(w))]
        o+=w+[s]*(1+int(r.geometric(.5)))
    return o[:n]
class Net:
    def __init__(q,U,leak=.5,g=0.,f=.5,flow=1,cap=3.): q.U=U;q.l=leak;q.g=g;q.f=f;q.flow=flow;q.cap=cap;q.M=np.zeros((D,D));q.m=np.zeros(D);q.ub=U.mean(0)*0+.25
    def step(q,z,drive,eta=0.,lines=True):
        e=z-q.m; I=q.M@e; u=drive-q.ub
        if eta: q.M+=eta*np.outer(q.g*e+q.f*u-I,e)/(1+e@e); q.ub+=(drive-q.ub)/64
        z1=np.clip(q.l*z+drive+(I if lines and q.flow else 0),-q.cap,q.cap)
        if eta: q.m+=(z1-q.m)/64
        return z1,I
    def live(q,seq,eta=.1):
        z=q.m.copy()
        for w in seq: z,_=q.step(z,q.U[w],eta)
        return q
    def rest(q):
        z=q.m.copy()
        for _ in range(100): z,_=q.step(z,q.U[s])
        return z
    def hist(q,k,L,cut=False):
        z,_=q.step(q.rest(),q.U[(a,c)[k]])
        for i in range(L): z,_=q.step(z,q.U[x],lines=not cut)
        return z
    def clear(q,r,n=200):                     # what plain b and plain d look like, each alone from the hub: no history, no label of context
        A=[q.step(q.rest(),q.U[w])[0] for w in (b,d)]; w=(A[0]-A[1]); return w,w@(A[0]+A[1])/2
def one(sd,mode='dir',Ls=range(1,11),n=4000,eta=.1,ret=False,**kw):
    r=np.random.default_rng(sd); U=(r.random((6,D))<.5)*.5; N=Net(U,**kw); N.live(walk(r,n,mode),eta); w,t=N.clear(r)
    amb=(U[b]+U[d])/2; out=[]; cut=[]
    def read(z): 
        z1=N.l*z+amb+N.M@(z-N.m); return w@np.clip(z1,-N.cap,N.cap)
    for L in Ls:
        h=[read(N.hist(k,L)) for k in (0,1)]; out.append(h[0]-h[1]); c0=[read(N.hist(k,L,True)) for k in (0,1)]; cut.append(c0[0]-c0[1])
        out[-1]=(h[0]>t)and(h[1]<t) ; cut[-1]=(c0[0]>t)and(c0[1]<t)
    return out,cut,abs(np.linalg.eigvals(N.l*np.eye(D)+N.M)).max()
if __name__=='__main__':
    for n,k in {'dir':{},'shuf':dict(mode='shuf'),'loose':dict(mode='loose'),'swap':dict(mode='swap'),'noflow':dict(flow=0),'noflow slow.8':dict(flow=0,leak=.8),'noflow slow.9':dict(flow=0,leak=.9),'g.3':dict(g=.3),'g.3 shuf':dict(g=.3,mode='shuf'),'g.4':dict(g=.4),'f1':dict(f=1.),'f.25 g.3':dict(f=.25,g=.3),'g.3 f0':dict(g=.3,f=0)}.items():
        R=[one(i,**k) for i in range(32)]; print(f'{n:14s} both right L=1..10',np.round(np.mean([x_[0] for x_ in R],0),2),'| lines off in the middle',np.round(np.mean([x_[1] for x_ in R],0),2)[[0,2,4,6]],'rho %.2f'%np.mean([x_[2] for x_ in R]),flush=True)
