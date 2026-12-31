import numpy as np, sys
A,G,V,K=240,32,4,12
def world(kind,r,A=A,G=G,K=K,noise=.1,lived=.5):
    z=r.integers(K,size=A); M=r.integers(V,size=(K,G))[z]
    if kind=='same': Y=M
    if kind=='perm': P=np.array([r.permutation(V) for _ in range(A)]); Y=np.take_along_axis(P,M,1)
    if kind=='half': P=np.array([r.permutation(V) if r.random()<.5 else np.arange(V) for _ in range(A)]); Y=np.take_along_axis(P,M,1)
    if kind=='none': Y=r.integers(V,size=(A,G))
    L=r.random((A,G))<lived; O=np.where(r.random((A,G))<noise,r.integers(V,size=(A,G)),Y); return Y,L,O
class Net:
    """mode: fixed = one number per tie (same answer only); free = contacts start empty; anchor = contacts start on 'same answer'"""
    def __init__(s,mode,r,C=120,th=3.,anchor=1.5,comp=.5,leak=.8,keep=3,wit=0.,how='reset',rate=0.,speak=1.,prop=0.):
        s.mode,s.r,s.C,s.th,s.comp,s.leak,s.keep=mode,r,C,th,comp,leak,keep; s.wit=wit; s.how=how; s.rate=rate; s.speak=speak; s.prop=prop; s.A,s.G=A,G
        s.W=np.zeros((C,G,V)); s.mine=np.zeros((A,C,G),np.int8)-1; s.amt=np.zeros((A,C,G)); s.tie=np.zeros((A,C)); s.T=np.zeros((A,C,V,V)); s.own=np.full((A,G),-1)
        s.F0=np.eye(V)*(anchor if mode=='anchor' else 1. if mode=='fixed' else 0.); s.look=0
    def others(s,a):          # what the cell holds on each line apart from what I wrote there myself
        W=s.W.copy(); c,g=np.nonzero(s.mine[a]>=0); W[c,g,s.mine[a,c,g]]-=s.amt[a,c,g]; return W
    def beat(s,a):
        g=np.flatnonzero(s.own[a]>=0)
        if len(g)==0: return
        s.r.shuffle(g); y=s.own[a,g]; W=s.others(a); on=np.flatnonzero((W>.3).any((1,2))); n=len(on); best=-9; F=None
        if n:
            w=W[on][:,g]; k=w.argmax(2); top=w.max(2); ok=(top>.3)&(top>.5*w.sum(2)); s.look+=ok.sum()
            if s.how=='loo' and s.mode!='fixed':       # contacts hold what every line left; a line is guessed with its own share taken out
                Kh=np.eye(V)[k]*ok[...,None]; Yh=np.eye(V)[y]; N=np.einsum('clk,ly->cky',Kh,Yh); F=s.F0+N*(1+2*s.comp)-s.comp*N.sum(2,keepdims=True)-s.comp*N.sum(1,keepdims=True)
                row=F[np.arange(n)[:,None],k]+s.comp-(1+s.comp)*Yh[None]; m=row.max(2); say=ok&(m>0); right=say&(row.argmax(2)==y[None]); hit=right.sum(1)*1.; miss=(say&~right).sum(1)*1.; F=np.clip(F,0,4)
            else:
                F=np.repeat(s.F0[None],n,0); F=np.where((s.tie[a,on]>1)[:,None,None],s.T[a,on],F) if s.how=='carry' and s.mode!='fixed' else F; hit=np.zeros(n); miss=np.zeros(n); i=np.arange(n)
                for j in range(len(g)):                       # lines sound one after another; each is first guessed, then learned
                    kk=k[:,j]; row=F[i,kk]; q=ok[:,j]; m=row.max(1); say=q&(m>0); right=say&(row.argmax(1)==y[j]); hit+=right; miss+=say&~right
                    if s.mode!='fixed':
                        d=q*1.; F[i,kk]-=s.comp*d[:,None]; F[i,:,y[j]]-=s.comp*d[:,None]; F[i,kk,y[j]]+=(1+2*s.comp)*d; np.clip(F,0,4,out=F)
            score=2*(hit-(hit+miss)/V)-miss; o=np.argsort(-score)[:s.keep]; o=[z for z in o if score[z]>max(s.th,s.prop*len(g)) and score[z]>=s.rate*(hit[z]+miss[z])]
        else: o=[]
        # leave every cell I no longer fit
        stay={on[z] for z in o}
        for c in np.flatnonzero(s.tie[a]>0):
            q=s.mine[a,c]>=0; gg=np.flatnonzero(q); s.W[c,gg,s.mine[a,c,gg]]=np.maximum(0,s.W[c,gg,s.mine[a,c,gg]]-s.amt[a,c,gg]); s.mine[a,c]=-1; s.amt[a,c]=0; s.tie[a,c]=0; s.T[a,c]=0
        if not o:
            free=np.flatnonzero(s.W.sum((1,2))<.3)
            if len(free)==0: return
            o=[0]; on=free[:1]; F=np.eye(V)[None]*1.; score=np.array([.1]); 
        for z in o:
            c=on[z]; f=F[z]; s.T[a,c]=f; s.tie[a,c]=score[z]
            back=f.argmax(0); good=(f.max(0)>0)&(f.argmax(1)[back]==np.arange(V))     # the same contacts read the other way
            for gg,yy in zip(g,y):
                if good[yy]: s.W[c,gg,back[yy]]+=1; s.mine[a,c,gg]=back[yy]; s.amt[a,c,gg]=1
    def night(s):
        for a in s.r.permutation(A): s.beat(a)
        s.W*=s.leak; s.amt*=s.leak
    def read(s):
        P=np.full((A,G),-1)
        for a in range(A):
            c=np.flatnonzero(s.tie[a]>s.speak)
            if len(c)==0: continue
            W=s.others(a)[c]; top=W.max(2); k=W.argmax(2); q=(top>max(.3,s.wit))&(top>.5*W.sum(2)); t=s.T[a,c][np.arange(len(c))[:,None],k]; say=q&(t.max(2)>0); L=say*s.tie[a,c][:,None]*top/(W.sum(2)+1); b=L.argmax(0); gg=np.arange(G); P[a]=np.where(L[b,gg]>0,t.argmax(2)[b,gg],-1)
        return P
def live(net,L,O,r,days=5,nights=4):
    a,g=np.nonzero(L); o=r.permutation(len(a))
    for d in np.array_split(o,days):
        for i in d: net.own[a[i],g[i]]=O[a[i],g[i]]
        for _ in range(nights): net.night()
def search(L,O,r,rel,p=8):
    X=np.eye(V)[O]*L[...,None]; Lf=L*1.; n=Lf@Lf.T; np.fill_diagonal(n,0)
    if not rel:
        S=np.einsum('agv,bgv->ab',X,X)-n/V; np.fill_diagonal(S,0); W=np.maximum(S/np.maximum(n,1),0)**4; T=np.einsum('ab,bgv->agv',W,X)
    else:
        C=np.einsum('agv,bgw->abvw',X,X); C[np.arange(A),np.arange(A)]=0; P=(C+.3)/(C.sum(2,keepdims=True)+.3*V); mi=np.log(P*V); W=np.maximum((C*mi).sum((2,3))/np.maximum(n,1),0)**p; T=np.einsum('ab,abvw,bgw->agv',W,mi,X)
    return (T+1e-9*r.random(T.shape)).argmax(2)
def sorted_(L,O,r,rel,tries=12,rounds=25):
    # batch reference: told K, sees everything at once, sorts and re-sorts; rel = may rename answers per cue
    from itertools import permutations
    X=np.eye(V)[O]*L[...,None]; PP=np.array(list(permutations(range(V)))) if rel else np.arange(V)[None]; XP=X[:,:,PP]          # a g p k
    top=-1e18
    for _ in range(tries):
        z=np.zeros(A,int); p=np.zeros(A,int); N=np.zeros((K,G,V)); seed=[r.integers(A)]
        N[0]=X[seed[0]]; 
        for k in range(1,K):
            LL=np.einsum('agpk,cgk->acp',XP,np.log((N[:k]+.2)/(N[:k].sum(2,keepdims=True)+.2*V))).max((1,2)); u=r.choice(np.argsort(LL)[:20]); N[k]=X[u]
        for _ in range(rounds):
            lp=np.log((N+.2)/(N.sum(2,keepdims=True)+.2*V)); LL=np.einsum('agpk,cgk->acp',XP,lp).reshape(A,-1); b=LL.argmax(1); z,p=np.divmod(b,len(PP)); N=np.zeros((K,G,V)); np.add.at(N,z,XP[np.arange(A),:,p])
        t=LL.max(1).sum()
        if t>top: top=t; T=np.zeros((A,G,V)); T[np.arange(A)[:,None,None],np.arange(G)[None,:,None],PP[p][:,None,:]]=N[z]
    return (T+1e-9*r.random(T.shape)).argmax(2)
def one(job):
    global A,G,K
    kind,seed,kw=job; kw=dict(kw); w=kw.pop('w',{}); A,G,K=w.get('A',240),w.get('G',32),w.get('K',12); modes=kw.pop('modes',('fixed','free','anchor')); ref=kw.pop('ref',True); r=np.random.default_rng(seed); Y,L,O=world(kind,r,A,G,K,w.get('noise',.1),w.get('lived',.5)); q=~L; out={}
    for m in modes:
        rr=np.random.default_rng(seed+1); mm,_,hw=m.partition('/'); n=Net(mm,rr,**{**kw,**({'how':hw.split('@')[0]} if hw else {}),**(dict(zip(('th','rate','speak','prop'),map(float,hw.split('@')[1:]))) if '@' in hw else {})}); live(n,L,O,rr); P=n.read(); s=(P>=0)&q
        out[m]=(100*(P==Y)[q].mean(),100*s.sum()/q.sum(),100*(P==Y)[s].mean() if s.any() else np.nan,int((n.W.sum((1,2))>.5).sum()),int((n.W>.1).sum()+(n.T>0).sum()))
    for m,f in (('search',lambda:search(L,O,r,0)),('search-rel20',lambda:search(L,O,r,1,20)),('sorted-rel',lambda:sorted_(L,O,r,1))) if ref else ():
        P=f(); out[m]=(100*(P==Y)[q].mean(),100,100*(P==Y)[q].mean(),0,int(L.sum()))
    return kind,out
def table(kinds,seeds,**kw):
    from concurrent.futures import ProcessPoolExecutor
    import os
    with ProcessPoolExecutor(os.cpu_count()) as ex: R=list(ex.map(one,[(k,s,kw) for k in kinds for s in seeds]))
    return R
def show(R):
    for k in dict.fromkeys(x[0] for x in R):
        print(k)
        for m in R[0][1]:
            Z=np.array([x[1][m] for x in R if x[0]==k],float); print(f"   {m:11s} correct {Z[:,0].mean():5.1f}±{1.96*Z[:,0].std(ddof=1)/len(Z)**.5:.1f}  answers {Z[:,1].mean():5.1f}  right-when-answering {np.nanmean(Z[:,2]):5.1f}  cells {Z[:,3].mean():.0f}  contacts {Z[:,4].mean():.0f}",flush=True)
