"""The same histories, given to the Q3 circuit and to a search that trusts newer words more. Two cues that agree (kin) or disagree (strangers) on eight other contexts."""
import sys, os; from pathlib import Path
E_=Path(os.environ.setdefault('BIONN',str(Path(__file__).resolve().parents[2])))/'experiments'; sys.path[:0]=[str(E_/'bioF7Q3Work'),str(E_/'bioF7Q3Pulse')]
from world import *; from speak import pulses; from concurrent.futures import ProcessPoolExecutor
a,b,u,v,G,N=0,1,0,1,9,8
H=dict(P=[(b,v),(a,v),(b,u)],Q=[(b,u),(a,v),(b,v)],agreed0=[(b,v),(a,v)],agreed=[(b,v),(a,v),(b,u)],never0=[(b,u),(a,v)],never=[(b,u),(a,v),(b,u)])
def one_(j):
    s,kin,rep=j; r=np.random.default_rng(s); X=r.integers(0,V,N); Y=X if kin else (X+r.integers(1,V,N))%V; base=[(c,g+1,int(z[g])) for c,z in ((a,X),(b,Y)) for g in range(N) for _ in range(2)]; base=[base[i] for i in r.permutation(len(base))]; o={}
    for n,h in H.items():
        put5(fair=1); m=Mem(8,G,s); m.live(base,2); m.live([],6)
        for c,w in h: m.live([(c,0,w)]*rep,1); m.live([],4)
        W=dict(Q=[(a,0,'')],s=s); M=pulses(W,m)[0,:,0]; o[n]=(float(M[u]-M[v]),m.ask(a,0)[0]==u)
        # search: own words and the other's, weighted by how alike the rest is, newer words count more
        t=len(h); sim=((X==Y).sum()-N/V)/np.sqrt(N+3); e=sum((1 if w==u else -1)*(1. if c==a else max(0,sim))*.5**(t-1-i) for i,(c,w) in enumerate(h)); o[n+' s']=(e,e>0)
    return o
if __name__=='__main__':
    S=200
    for rep in (1,3):
        for kin in (1,0):
            with ProcessPoolExecutor(os.cpu_count()) as ex: R=list(ex.map(one_,[(5000+i,kin,rep) for i in range(S)]))
            print('== each event lived',rep,'times |','kin' if kin else 'strangers')
            for t,n in (('','Q3'),(' s','search')):
                g=lambda k: np.array([x[k+t][0] for x in R],float); w=lambda k: 100*np.mean([x[k+t][1] for x in R]); ci=lambda x: f'{x.mean():+.2f} ± {1.96*x.std(ddof=1)/S**.5:.2f}'
                print(f'  {n}: order P-Q',ci(g('P')-g('Q')),'| pull after agreeing',ci(g('agreed')-g('agreed0')),'| pull never agreed',ci(g('never')-g('never0')),'| difference',ci((g('agreed')-g('agreed0'))-(g('never')-g('never0'))),f"| answers u: agreed {w('agreed'):.0f}% never {w('never'):.0f}%")
