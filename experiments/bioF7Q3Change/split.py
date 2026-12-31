"""Does the last answer part? changed: a and its companions agreed on v, then the companions say u again and again. exception: the companions said u all along and a said v.
A memory that tells them apart ends at u in the first and stays at v in the second."""
from q3 import *; import itertools, ideal
C_=5; A=12
def go(j):
    s,k,n=j; r=np.random.default_rng(s); X=r.integers(0,V,N); base=[(c,g+1,int(X[g])) for c in range(C_+1) for g in range(N) for _ in range(2)]; base=[base[i] for i in r.permutation(len(base))]; o={}
    for name,first in (('changed',v),('exception',u)):
        put5(fair=1); m=Mem(A,G,s); m.live(base,2); m.live([],6); h=[]
        for _ in range(k): h.append([(0,v)]+[(c,first) for c in range(1,C_+1)])
        for _ in range(n): h.append([(c,u) for c in range(1,C_+1)])
        for day in h: m.live([(c,0,w) for c,w in day],1); m.live([],4)
        M=pulses(dict(Q=[(0,0,'')],s=s),m)[0,:,0]; sim=(N-N/V)/np.sqrt(N+3); L=len(h)
        f=lambda own: sum((1 if w==u else -1)*(own if c==0 else sim)*.5**(L-1-i) for i,day in enumerate(h) for c,w in day)
        last={}; [last.__setitem__(c,w) for day in h for c,w in day]
        o[name]=dict(Q3=M[u]>M[v],**{'search, newer counts more':f(sim)>0,'own word first':last[0]==u,'search without time':sum((1 if w==u else -1)*(1 if c else 1) for day in h for c,w in day)>0})
    return o
if __name__=='__main__':
    for k in (1,2,4):
        for n in (1,2,4):
            with ProcessPoolExecutor(os.cpu_count()) as ex: R=list(ex.map(go,[(6000+i,k,n) for i in range(60)]))
            print(f'agreed/differed {k} days, news {n} days |',' | '.join(f"{m}: changed->u {100*np.mean([x['changed'][m] for x in R]):.0f}%, exception stays v {100*np.mean([not x['exception'][m] for x in R]):.0f}%" for m in R[0]['changed']),flush=True)
    g=dict(s=(.5,.8,.95),h=(0,.01,.05,.1,.2),x=(0,.01,.05,.1,.2),e=(.02,.1,.25)); c=dict()
    for p in itertools.product(*g.values()):
        ok=[]
        for k in (1,2,4):
            for n in (1,2,3,4):
                d=ideal.d; ok.append(d([('b',v),('a',v)]*k+[('b',u)]*n,p)>1e-9 and d([('b',u),('a',v)]*k+[('b',u)]*n,p)<-1e-9)
        t=(p[1]>0,p[2]>0,p[0]); c.setdefault(t,[]).append(any(ok))
    for t in sorted(c): print('ideal | changes possible',t[0],'exceptions possible',t[1],'same kind prob',t[2],f'parts for some length: {sum(c[t])}/{len(c[t])}')
