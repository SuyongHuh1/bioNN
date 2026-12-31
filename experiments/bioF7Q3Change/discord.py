"""Conditions 5 again, harder: companions disagree among themselves, other kinds talk in the same context, and nobody is told who the companions are.
96 cues of 6 kinds, 16 shared contexts (each cue lived half of them, 10% wrong). Six more contexts, one probe each (one cue of each kind). Five of the probe's kind and five of another kind speak every day; every word of a companion is replaced by another word with chance rho.
changed: companions said v with the probe for k days, then u for n days. exception: they said u from the start. quiet: they said v all along.
Vector ablations: letting go of agreed records (as is), never letting go, keeping no records at all, never letting go but yielding.
Tables find companions themselves from agreement on the shared contexts. 'one bit' keeps the latest word per cell and one bit: my companions once agreed with this. 'log' keeps every event with its day and works it out when asked."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from vec import *; import copy, json, time
A,K,N,P=96,6,16,6; G=N+P; SC=('changed','exception','quiet')
class Bare(Vec):   # no records survive a night
    def night(s): super().night(); s.val,s.str,s.w={},{},{}
MOD={'vector, lets go':(Vec,dict(age=False,yield_=False)),'vector, never lets go':(Vec,dict(age=False,yield_=False,let=2.)),'vector, no records':(Bare,dict(age=False,yield_=False)),'vector, never lets go but yields':(Vec,dict(age=False,yield_=True,let=2.)),'vector, both fixes':(Vec,{}),'vector, lets go, 16 cells':(Vec,dict(age=False,yield_=False,D=16))}
def world(s):
    r=np.random.default_rng(s); kind=np.arange(A)%K; X=r.integers(0,V,(K,N))[kind]; L=r.random((A,N))<.5; pr=[int(r.choice(np.where(kind==i)[0])) for i in range(K)]; wrong=r.random((A,N))<.1; X=np.where(wrong,(X+r.integers(1,V,(A,N)))%V,X)
    e=[(c,g,int(X[c,g])) for c in range(A) for g in range(N) if L[c,g] for _ in range(2)]; base=[e[i] for i in r.permutation(len(e))]
    pick=lambda i,q: [int(c) for c in r.permutation([c for c in range(A) if kind[c]==i and c!=q])[:5]]
    return r,kind,base,[dict(q=pr[i],g=N+i,mates=pick(i,pr[i]),others=pick((i+1)%K,-1),v=int(r.integers(V)),d=int(r.integers(1,V)),z=int(r.integers(V))) for i in range(K)]
def story(r,Q,sc,k,n,rho):
    D_=[]
    for t in range(k+n):
        ep=[]
        for q in Q:
            v_,u_=q['v'],(q['v']+q['d'])%V; w=v_ if sc=='quiet' or (sc=='changed' and t<k) else u_
            if t<k: ep.append((q['q'],q['g'],v_))
            ep+=[(c,q['g'],w if r.random()>=rho else int((w+r.integers(1,V))%V)) for c in q['mates']]+[(c,q['g'],q['z']) for c in q['others']]
        D_.append([ep[i] for i in r.permutation(len(ep))])
    return D_
def kin(T,q):   # chance that each cue is of q's kind, from the shared contexts alone; .8 and .25 are the world's own rates
    S=T[:,:N]; both=(S>=0)&(S[q]>=0); m=(both&(S==S[q])).sum(1); d=both.sum(1)-m; o=np.log(1/5)+m*np.log(.8/.25)+d*np.log(.2/.75); w=1/(1+np.exp(-o)); w[q]=0; return w
def vote(T,w,g): o=T[:,g]>=0; return np.bincount(T[o,g],w[o],V)
def tables(base,D_,Q):
    T=np.full((A,G),-1)
    for c,g,y in base: T[c,g]=y
    W={q['q']:kin(T,q['q']) for q in Q}; bit={q['q']:False for q in Q}; hist={q['q']:[] for q in Q}
    for ep in D_:
        for c,g,y in ep: T[c,g]=y
        for q in Q:
            b=vote(T,W[q['q']],q['g']); hist[q['q']].append(b); own=T[q['q'],q['g']]
            if own>=0 and b.argmax()==own and b.max()>0: bit[q['q']]=True
    o={x:[] for x in ('table, latest words of companions','table, one bit','log')}
    for q in Q:
        b=vote(T,W[q['q']],q['g']); own=T[q['q'],q['g']]; h=hist[q['q']]; days=[t for t,ep in enumerate(D_) if any(c==q['q'] and g==q['g'] for c,g,_ in ep)]
        o['table, latest words of companions'].append(int(b.argmax())); o['table, one bit'].append(int(b.argmax() if bit[q['q']] else own))
        then=sum(h[t] for t in days); o['log'].append(int(sum(h[days[-1]+1:]).argmax() if then.argmax()==own else own))   # agreed while I was living it?
    return o
def base_(s):
    r,kind,base,Q=world(s); M={}
    for x,(C,kw) in MOD.items(): m=C(A,G,s+1,**kw); m.live(base,8); m.live([],12); M[x]=m
    return M
def go(s,cells):
    t0=time.time(); B=base_(s); out=[]
    for k,n,rho in cells:
        r,kind,base,Q=world(s); r=np.random.default_rng([s,k,n,int(100*rho)]); o={}
        for sc in SC:
            D_=story(r,Q,sc,k,n,rho); z={}
            for x,m in B.items():
                m=copy.deepcopy(m)
                for ep in D_: m.live(ep,1); m.live([],4)
                z[x]=[m.ask(q['q'],q['g']) for q in Q]
            put5(fair=1); m=Mem(A,G,s); m.live(base,8); m.live([],12)
            for ep in D_: m.live(ep,1); m.live([],4)
            Z=pulses(dict(Q=[(q['q'],q['g'],'') for q in Q],s=s),m)[:,:,0]; z['Q3']=[int(y.argmax()) if y.max()>0 else -1 for y in Z]
            z.update(tables(base,D_,Q)); o[sc]={x:[int(y==((q['v']+q['d'])%V if sc=='changed' else q['v'])) for y,q in zip(a_,Q)] for x,a_ in z.items()}
        out.append(((k,n,rho),o))
    return out,time.time()-t0
def f(j): return go(*j)
if __name__=='__main__':
    S=int(sys.argv[1]); CE=[(k,n,rho) for rho in (0,.2,.4) for k,n in ((1,1),(1,3),(2,2),(4,1),(4,3))]
    with ProcessPoolExecutor(os.cpu_count()) as ex: R=[x[0] for x in ex.map(f,[(8000+i,CE) for i in range(S)])]
    Path(__file__).with_name('discord.json').write_text(json.dumps(R)); from discord_show import show; show(R)
