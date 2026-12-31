import sys; _a=sys.argv; sys.argv=['x']; from pathlib import Path; HERE=Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent/'bioF7Q3Work'))
sys.path[:0]=[str(HERE.parent/'bioF7Q3Pulse')]
import world as qw, numpy as np
from speak import pulses
sys.argv=_a; V=4; CAT=('lived','unlived','exception','news heard','news unheard')
def make(kind,s,A=240,G=32,K=12,lived=.5,noise=.1,exc=.05,news=2,heard=.25,times=(1,2,3)):
    r=np.random.default_rng(s*103+11); h=r.permutation(G)[:G//2]
    if kind=='traits': z=r.integers(V,size=(A,3)); j=r.integers(3,size=G); P=np.array([r.permutation(V) for _ in range(G)]); X=P[np.arange(G)[None],z[:,j]]; N=(X+r.integers(1,V,size=G)[None])%V
    else:
        k1,k2=r.integers(K,size=A),r.integers(K,size=A); k2=k2 if kind=='face' else k1; rule=r.integers(V,size=(2,K,G)); new=(rule+r.integers(1,V,size=rule.shape))%V; f=np.zeros(G,bool); f[h]=kind=='face'
        X=np.where(f[None],rule[1][k2],rule[0][k1]); N=np.where(f[None],new[1][k2],new[0][k1])
    E=r.random((A,G))<exc; X=np.where(E,(X+r.integers(1,V,size=(A,G)))%V,X); Z=X.copy(); ch=r.permutation(G)[:news]; Z[:,ch]=np.where(E[:,ch],X[:,ch],N[:,ch])
    say=lambda v:int(v) if r.random()>=noise else int((v+r.integers(1,V))%V); L=r.random((A,G))<lived; mixd=lambda e:[e[i] for i in r.permutation(len(e))]
    e1=mixd([(a,g,say(X[a,g])) for a in range(A) for g in range(G) if L[a,g] for _ in range(r.choice(times))]); H=np.zeros((A,G),bool); H[:,ch]=r.random((A,news))<heard; e2=mixd([(a,int(g),say(Z[a,g])) for a in range(A) for g in ch if H[a,g] for _ in range(2)])
    c=np.full((A,G),1); c[L]=0; c[E]=2; c[~L&E]=-1; c[:,ch]=np.where(E[:,ch],-1,np.where(H[:,ch],3,4)); return dict(X=X,E=E,A=A,G=G,K=K,Z=Z,e1=e1,e2=e2,cat=c,L=L,s=s,ch=ch)
def q3(W,**k):
    m=qw.live(W,fair=1,rest=20,**k); P=np.array([[(-1 if (v:=m.ask(a,g)[0]) is None else v) for g in range(W['G'])] for a in range(W['A'])]); return P,m.bits()
def q3p(W,**k):
    W=dict(W,Q=[(a,g,'') for a in range(W['A']) for g in range(W['G'])]); m=qw.live(W,fair=1,rest=20,**k); E=pulses(W,m)[:,:,0].reshape(W['A'],W['G'],V); return np.where(E.max(2)>0,E.argmax(2),-1)
class Mix:
    def __init__(s,W,seed,D=48,lr=.1,udec=.06,wdec=.06,const=.05,tie='pos',let=.5,rel='hard',keep_=True,init=.3):
        s.r=np.random.default_rng(seed); s.A,s.G,s.D=W['A'],W['G'],D; s.k=(lr,udec,wdec,const,tie,let,rel); s.W=.3*s.r.standard_normal((s.G,V,D)); s.u=np.abs(init*s.r.standard_normal((s.A,D))) if tie=='pos' else init*s.r.standard_normal((s.A,D)); s.val={}; s.str={}; s.gone=set(); s.release=keep_
    def p(s,a,g): x=s.W[g]@s.u[a]; x=np.exp(x-x.max()); return x/x.sum()
    def learn(s,x,h,y,cells=True,scale=1.):
        lr,ud,wd,co,tie,_,_=s.k; ua=s.u[x]; w=s.W[h]; e=-s.p(x,h); e[y]+=1; e*=scale; du=e@w
        if cells: s.W[h]=w+lr*(e[:,None]*ua-wd*scale*w)
        ua=ua+lr*(du-ud*ua); s.u[x]=np.maximum(ua-lr*co,0) if tie=='pos' else ua
    def event(s,a,g,y):
        c=(a,g); s.learn(a,g,y)
        if c in s.gone:
            if s.p(a,g).argmax()!=y: s.gone.discard(c); s.val[c]=y; s.str[c]=1
        elif c in s.val:
            if s.val[c]==y: s.str[c]=min(3,s.str[c]+1)
            else:
                s.str[c]-=1
                if s.str[c]<=0: s.val[c]=y; s.str[c]=1
        else: s.val[c]=y; s.str[c]=1
    def night(s):
        _,_,_,_,_,let,rel=s.k; L=list(s.val.items())+[(c,None) for c in s.gone]
        for i in s.r.permutation(len(L)):
            (a,g),y=L[i]
            if y is not None: s.learn(a,g,y)
            elif rel!='none': s.learn(a,g,int(s.p(a,g).argmax()),cells=rel=='hard')
        if s.release:
            for c,y in list(s.val.items()):
                q=s.p(*c)
                if q.argmax()==y and q[y]>let: del s.val[c],s.str[c]; s.gone.add(c)
    def live(s,ep,naps):
        n=len(ep)
        for i,(a,g,y) in enumerate(ep):
            s.event(a,g,y)
            for _ in range((i+1)*naps//n-i*naps//n): s.night()
        if not n:
            for _ in range(naps): s.night()
    def out(s):
        P=np.einsum('ad,gvd->agv',s.u,s.W).argmax(2)
        for c,y in s.val.items(): P[c]=y
        return P
def mix(W,**k): m=Mix(W,W['s']+1,**k); m.live(W['e1'],8); m.live([],20); m.live(W['e2'],2); m.live([],4); return m.out(),len(m.val),float((m.u>.05).sum()),m
def table_(W):
    n=np.zeros((W['A'],W['G'],V)); last=np.full((W['A'],W['G']),-1)
    for a,g,y in W['e1']+W['e2']: n[a,g,y]+=1; last[a,g]=y
    return np.where(n.sum(2)>0,(n+1e-3*np.eye(V)[last]).argmax(2),-1),n
def search_(W):
    P,n=table_(W); X=np.eye(V)[P]*(P>=0)[...,None]; B=(P>=0)*1.; m=B@B.T; S=np.einsum('agv,bgv->ab',X,X)-m/V; np.fill_diagonal(S,0); w=np.maximum(S/np.maximum(m,1),0)**4; T=np.einsum('ab,bgv->agv',w,X); return np.where(P>=0,P,T.argmax(2))
def score(W,P): return [100*(P==W['Z'])[W['cat']==i].mean() for i in range(5)]
def one(job):
    kind,s,cfg,wk=job; W=make(kind,s,**wk); o={}; P,b=q3(W); o['Q3 circuit']=score(W,P)+[b/len(W['e1']+W['e2'])]; o['Q3 circuit, pulse']=score(W,q3p(W))+[0]; o['search']=score(W,search_(W))+[0]
    for n,c in cfg.items(): P,kept,ties,_=mix(W,**c); o[n]=score(W,P)+[kept]
    return kind,o
def table(kinds,seeds,cfg,wk={}):
    from concurrent.futures import ProcessPoolExecutor
    import os
    with ProcessPoolExecutor(os.cpu_count()) as ex: return list(ex.map(one,[(k,s,cfg,wk) for k in kinds for s in seeds]))
def show(T):
    for k in dict.fromkeys(x[0] for x in T):
        print(f'{k:22s}'+''.join(f'{c:>14s}' for c in CAT)+'   kept or bits')
        for m in T[0][1]: Z=np.array([x[1][m] for x in T if x[0]==k]); print(f'  {m:20s}'+''.join(f'{v:14.1f}' for v in np.nanmean(Z,0)),flush=True)
