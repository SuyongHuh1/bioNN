import sys; from pathlib import Path; HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE))
import lifemix as lm, numpy as np
V=4
class Mix2(lm.Mix):
    """dim: how fast the trace of having lived something fades per rest; floor: least weight an old line is rehearsed with
    after: what is rehearsed once the news has come (diagnosis only): all | nogone | nokept | none | oracle (nothing old on the changed lines)"""
    def __init__(s,W,seed,dim=0.,floor=0.,after='all',**k): super().__init__(W,seed,**k); s.dim,s.floor,s.after=dim,floor,after; s.lit={}; s.late=False; s.new=set(); s.ch=set(map(int,W['ch']))
    def learn(s,x,h,y,cells=True,scale=1.):
        lr,ud,wd,co,tie,_,_=s.k; ua=s.u[x]; w=s.W[h]; e=-s.p(x,h); e[y]+=1; du=e@w; lr=lr*scale
        if cells: s.W[h]=w+lr*(e[:,None]*ua-wd*w)
        s.u[x]=np.maximum(ua+lr*(du-ud*ua-co),0)
    def event(s,a,g,y): super().event(a,g,y); s.lit[a,g]=1.; s.late and s.new.add((a,g))
    def night(s):
        let,rel=s.k[5],s.k[6]; A=s.after if s.late else 'all'; ok=lambda c,gone:c in s.new or A=='all' or (A=='nogone' and not gone) or (A=='nokept' and gone) or (A=='oracle' and c[1] not in s.ch)
        L=[(c,y) for c,y in s.val.items() if ok(c,False)]+[(c,None) for c in s.gone if ok(c,True)]
        for i in s.r.permutation(len(L)):
            c,y=L[i]; z=max(s.lit[c],s.floor) if s.dim else 1.
            if y is not None: s.learn(*c,y,scale=z)
            elif rel!='none': s.learn(*c,int(s.p(*c).argmax()),cells=rel=='hard',scale=z)
        for c,y in list(s.val.items()):
            q=s.p(*c)
            if q.argmax()==y and q[y]>let: del s.val[c],s.str[c]; s.gone.add(c)
        if s.dim:
            for c in s.lit: s.lit[c]*=1-s.dim
class Fast(Mix2):
    """no letting go by rule. what is mine is one more contact per answer on that line, taught by the same error but fast, and leaking by a constant: it stays only where the cells do not say it"""
    def __init__(s,W,seed,jump=3.,back=.5,ebb=.1,**k): super().__init__(W,seed,**k); s.F={}; s.jump,s.back,s.ebb=jump,back,ebb
    def both(s,c): x=s.W[c[1]]@s.u[c[0]]+s.F[c]; x=np.exp(x-x.max()); return x/x.sum()
    def mine(s,c,y,r): e=-s.both(c); e[y]+=1; s.F[c]=s.F[c]+r*e
    def event(s,a,g,y): c=(a,g); s.F.setdefault(c,np.zeros(V)); s.learn(a,g,y); s.mine(c,y,s.jump); s.lit[c]=1.
    def night(s):
        L=list(s.F)
        for i in s.r.permutation(len(L)):
            c=L[i]; y=int(s.both(c).argmax()); s.learn(*c,y,scale=max(s.lit[c],s.floor) if s.dim else 1.); s.mine(c,y,s.back); f=s.F[c]; s.F[c]=np.sign(f)*np.maximum(np.abs(f)-s.ebb,0)
        if s.dim:
            for c in s.lit: s.lit[c]*=1-s.dim
    def out(s):
        P=np.einsum('ad,gvd->agv',s.u,s.W); 
        for c,f in s.F.items(): P[c]+=f
        s.val={c:0 for c,f in s.F.items() if np.abs(f).max()>.3}; s.gone=set(s.F)-set(s.val); return P.argmax(2)
class Rel(Mix2):
    """rel: an old line is rehearsed as strongly as its trace stands beside the freshest trace on the same context line
    dn/up: my own contact weakens each time the cells say the same as I, and recovers when they do not. below half it no longer speaks; at nothing it is gone"""
    def __init__(s,W,seed,rel_=True,dn=0.,up=0.,fade=.1,yield_=False,power=1.,**k): super().__init__(W,seed,**k); s.yield_=yield_; s.power=power; s.rel_,s.dn,s.up,s.fade=rel_,dn,up,fade; s.w={}
    def event(s,a,g,y):
        c=(a,g); was=s.val.get(c); super().event(a,g,y)
        if c in s.val and s.val[c]!=was: s.w[c]=1.
    def night(s):
        top=np.zeros(s.G)
        for (a,g),z in s.lit.items(): top[g]=max(top[g],z)
        L=[(c,y) for c,y in s.val.items()]+[(c,None) for c in s.gone]
        for i in s.r.permutation(len(L)):
            c,y=L[i]; z=(s.lit[c]/top[c[1]])**s.power if s.rel_ else 1.; s.learn(*c,int(s.p(*c).argmax()) if y is None else y,scale=z)
        for c,y in list(s.val.items()):
            q=s.p(*c); same=q.argmax()==y
            if s.dn: s.w[c]=max(0.,s.w[c]-s.dn) if same else min(1.,s.w[c]+s.up)
            go=s.w[c]<=0 if s.dn and not s.yield_ else same and q[y]>s.k[5]
            if go: del s.val[c],s.str[c],s.w[c]; s.gone.add(c)
        for c in s.lit: s.lit[c]*=1-s.fade
    def out(s):
        P=np.einsum('ad,gvd->agv',s.u,s.W).argmax(2)
        for c,y in s.val.items():
            if not s.dn or s.w[c]>.5: P[c]=y
        return P
def run(W,n_old=20,fast=False,kind=None,**k):
    m=(Rel if kind=='rel' else Fast if fast else Mix2)(W,W['s']+1,**{'let':.65,**k}); m.live(W['e1'],8); m.live([],n_old); m.late=True; m.live(W['e2'],2); m.live([],4); return m
def parts(W,m):
    P=m.out(); Vv=np.einsum('ad,gvd->agv',m.u,m.W).argmax(2); u=W['cat']==4; k=np.zeros_like(u); g=k.copy()
    for c in m.val: k[c]=True
    for c in m.gone: g[c]=True
    f=lambda M,X:100*(X==W['Z'])[M].mean() if M.any() else np.nan
    return lm.score(W,P)+[f(u&~k&~g,P),f(u&g,P),f(u&k,P),f(u&k,Vv),100*(u&k).sum()/u.sum()]
NAMES=[*lm.CAT,'nu:never','nu:let go','nu:held','held,voice','%held']
def calm(W):
    r=np.random.default_rng(W['s']+5); X=W['X']; n=[(a,g,int(X[a,g]) if r.random()>=.1 else int((X[a,g]+r.integers(1,V))%V)) for a,g,_ in W['e2']]; H={(a,g) for a,g,_ in n}; c=np.full(X.shape,1); c[W['L']]=0; c[W['E']]=2; c[~W['L']&W['E']]=-1
    off=np.ones(W['G'],bool); off[W['ch']]=False; c[:,off]=-1
    for q in H: c[q]=3 if c[q]!=2 else 2
    return dict(W,e2=n,Z=X,cat=c)
def one(job):
    kind,s,cfg,wk=job; wk=dict(wk); cm=wk.pop('calm',False); W=lm.make(kind,s,**wk); W=calm(W) if cm else W; o={'Q3 pulse':lm.score(W,lm.q3p(W))+[np.nan]*5}
    for n,c in cfg.items(): o[n]=parts(W,run(W,**c))
    return kind,o
def table(kinds,seeds,cfg,wk={}):
    from concurrent.futures import ProcessPoolExecutor
    import os
    with ProcessPoolExecutor(os.cpu_count()) as ex: return list(ex.map(one,[(k,s,cfg,wk) for k in kinds for s in seeds]))
def brief(T):
    ks=list(dict.fromkeys(x[0] for x in T)); print(' '*44+''.join(f'{k+": lived unliv exc  heard unheard":>40s}' for k in ks))
    for m in T[0][1]: print(f'{m:44s}'+''.join('     '+''.join(f'{v:7.1f}' for v in np.nanmean(np.array([x[1][m][:5] for x in T if x[0]==k],float),0)) for k in ks),flush=True)
def show(T):
    for k in dict.fromkeys(x[0] for x in T):
        print(f'{k:20s}'+''.join(f'{c:>13s}' for c in NAMES))
        for m in T[0][1]: Z=np.array([x[1][m] for x in T if x[0]==k],float); print(f'  {m:18s}'+''.join(f'{v:13.1f}' for v in np.nanmean(Z,0)),flush=True)
