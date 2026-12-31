"""The vector model (newsmix.py's final form, copied from the other session: Mix -> Mix2 -> Rel with yield) put to conditions 4 and 5, beside the Q3 circuit and three plain memories.
readings of one and the same surprise: changed (they used to agree with me), exception (they never did), slip (one companion, once).
small: a cue and five companions, eight other contexts. big: 96 cues of 6 kinds, 16 other contexts; five of the cue's kind bring the news."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from q3 import *
class Vec:
    def __init__(s,A,G,seed,D=48,lr=.1,udec=.06,wdec=.06,const=.05,let=.65,init=.3,age=True,yield_=True,dn=1/6,up=1/12,fade=.1):
        s.r=np.random.default_rng(seed); s.A,s.G=A,G; s.k=(lr,udec,wdec,const,let); s.W=.3*s.r.standard_normal((G,V,D)); s.u=np.abs(init*s.r.standard_normal((A,D))); s.val,s.str,s.gone,s.lit,s.w={},{},set(),{},{}; s.age,s.yield_,s.dn,s.up,s.fade=age,yield_,dn,up,fade
    def p(s,a,g): x=s.W[g]@s.u[a]; x=np.exp(x-x.max()); return x/x.sum()
    def learn(s,x,h,y,scale=1.):
        lr,ud,wd,co,_=s.k; ua=s.u[x]; w=s.W[h]; e=-s.p(x,h); e[y]+=1; du=e@w; lr=lr*scale; s.W[h]=w+lr*(e[:,None]*ua-wd*w); s.u[x]=np.maximum(ua+lr*(du-ud*ua-co),0)
    def event(s,a,g,y):
        c=(a,g); was=s.val.get(c); s.learn(a,g,y)
        if c in s.gone:
            if s.p(a,g).argmax()!=y: s.gone.discard(c); s.val[c]=y; s.str[c]=1
        elif c in s.val:
            if s.val[c]==y: s.str[c]=min(3,s.str[c]+1)
            else:
                s.str[c]-=1
                if s.str[c]<=0: s.val[c]=y; s.str[c]=1
        else: s.val[c]=y; s.str[c]=1
        s.lit[c]=1.
        if c in s.val and s.val[c]!=was: s.w[c]=1.
    def night(s):
        top=np.zeros(s.G)
        for (a,g),z in s.lit.items(): top[g]=max(top[g],z)
        L_=list(s.val.items())+[(c,None) for c in s.gone]
        for i in s.r.permutation(len(L_)): c,y=L_[i]; s.learn(*c,int(s.p(*c).argmax()) if y is None else y,scale=s.lit[c]/top[c[1]] if s.age else 1.)
        for c,y in list(s.val.items()):
            q=s.p(*c); same=q.argmax()==y; s.w[c]=max(0.,s.w[c]-s.dn) if same else min(1.,s.w[c]+s.up)
            if same and q[y]>s.k[4]: del s.val[c],s.str[c],s.w[c]; s.gone.add(c)
        for c in s.lit: s.lit[c]*=1-s.fade
    def live(s,ep,naps):
        n=len(ep)
        for i,(a,g,y) in enumerate(ep):
            s.event(a,g,y)
            for _ in range((i+1)*naps//n-i*naps//n): s.night()
        if not n: [s.night() for _ in range(naps)]
    def ask(s,a,g): c=(a,g); return s.val[c] if c in s.val and (not s.yield_ or s.w[c]>.5) else int(s.p(a,g).argmax())
KIN=5
def setting(big,s):
    r=np.random.default_rng(s)
    if big: A,N_=96,16; kind=np.arange(A)%6; X=r.integers(0,V,(6,N_))[kind]; L=r.random((A,N_))<.5; mates=[c for c in range(1,A) if kind[c]==kind[0]][:KIN]
    else: A,N_=12,8; X=np.tile(r.integers(0,V,N_),(KIN+1,1)); L=np.ones(X.shape,bool); mates=list(range(1,KIN+1))
    e=[(c,g+1,int(X[c,g]) if r.random()>=.1 or not big else int((X[c,g]+r.integers(1,V))%V)) for c in range(len(X)) for g in range(N_) if L[c,g] for _ in range(2)]; return A,N_+1,[e[i] for i in r.permutation(len(e))],mates
def days(name,k,n,mates):
    al=lambda w: [(c,w) for c in mates]; me=[(0,v)]
    return {'changed':[me+al(v)]*k+[al(u)]*n,'exception':[me+al(u)]*k+[al(u)]*n,'slip':[me+al(v)]*k+[[(mates[0],u)]],
            'late u':[al(v)]*k+[me]+[al(u)]*k,'early u':[al(u)]*k+[me]+[al(v)]*k}[name]
MODELS={'vector':{},'vector, no yielding':dict(yield_=False),'vector, old rehearsed as before':dict(age=False),'vector, neither':dict(age=False,yield_=False)}
def go(j):
    big,s,k,n=j; A,G,base,mates=setting(big,s); o={}
    for name in ('changed','exception','slip','late u','early u'):
        D_=days(name,k,n,mates); z={}
        for q,kw in MODELS.items():
            m=Vec(A,G,s+1,**kw); m.live(base,8); m.live([],12)
            for d in D_: m.live([(c,0,w) for c,w in d],1); m.live([],4)
            z[q]=m.ask(0,0)
        put5(fair=1); m=Mem(A,G,s); m.live(base,8); m.live([],12)
        for d in D_: m.live([(c,0,w) for c,w in d],1); m.live([],4)
        M=pulses(dict(Q=[(0,0,'')],s=s),m)[0,:,0]; z['Q3']=int(M.argmax()) if M.max()>0 else -1
        L=len(D_); e=np.zeros(V); own=-1
        for i,d in enumerate(D_):
            for c,w in d: e[w]+=.5**(L-1-i); own=w if c==0 else own
        z['search, newer counts more']=int(e.argmax()); z['own word first']=own; o[name]=z
    return o
if __name__=='__main__':
    S=int(sys.argv[1]) if len(sys.argv)>1 else 60
    for big in (0,1):
        for k,n in ((1,1),(1,3),(2,2),(4,1),(4,3)):
            with ProcessPoolExecutor(os.cpu_count()) as ex: R=list(ex.map(go,[(big,7000+i,k,n) for i in range(S)]))
            print('== big' if big else '== small',f'| {k} days before, {n} days of news')
            for q in R[0]['changed']: f=lambda name,w: 100*np.mean([x[name][q]==w for x in R]); both=100*np.mean([x['changed'][q]==u and x['exception'][q]==v for x in R]); print(f"   {q:32s} changed->u {f('changed',u):4.0f}  exception=v {f('exception',v):4.0f}  both {both:4.0f}  slip=v {f('slip',v):4.0f} | order: u late {f('late u',u):4.0f} u early {f('early u',u):4.0f}",flush=True)
