"""How small can the memory be and still tell a change from an exception? the rule model on the device, for choosing the size that SPICE will solve."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from join import *
def tiny(s,A=6,N=4,mates=2):
    """two kinds of A/2 cues, N shared contexts that everybody lived, one more context for the question"""
    r=np.random.default_rng(s); kind=np.arange(A)%2; X=r.integers(0,V,(2,N)); X[1]=(X[0]+r.integers(1,V,N))%V; e=[(c,g,int(X[kind[c],g])) for c in range(A) for g in range(N)]; e=[e[i] for i in r.permutation(len(e))]; v=int(r.integers(V)); u=int((v+r.integers(1,V))%V); z=int(r.integers(V)); M=[c for c in range(1,A) if kind[c]==0][:mates]; O=[c for c in range(A) if kind[c]==1][:mates]; return e,v,u,z,M,O
def life(s,sc,k,n,A,N,D,dev,nights,cfg):
    e,v,u,z,M,O=tiny(s,A,N,A//2-1); m=Join(A,N+1,s+1,dev,**{**cfg,'D':D}); m.live(e,nights).live([],4)
    for t in range(k+n):
        w=v if sc=='changed' and t<k else u; ep=([(0,N,v)] if t<k else [])+[(c,N,w) for c in M]; r=np.random.default_rng([s,t]); m.live([ep[i] for i in r.permutation(len(ep))],1).live([],3)
    return int(m.out()[0,N]==(u if sc=='changed' else v))
def f(j): return life(*j)
if __name__=='__main__':
    J2=dict(TAIL,own=2,readb=1,gate=.2)
    for dev in ('ideal','FeFET (HZO)'):
        for A_,N_,D_ in ((4,3,4),(4,4,6),(6,4,4),(6,4,6),(6,4,8),(8,4,8),(8,6,8)):
            for nights in (12,20):
                R=[np.mean(pool(f,[(s,sc,2,2,A_,N_,D_,dev,nights,J2) for s in range(200)])) for sc in ('changed','exception')]; print(dev,'cues',A_,'contexts',N_,'cells',D_,'nights',nights,'changed %.0f exception %.0f'%tuple(100*x for x in R),'| steps about',(nights+4)*A_*N_+16*(A_*N_+A_//2),flush=True)
