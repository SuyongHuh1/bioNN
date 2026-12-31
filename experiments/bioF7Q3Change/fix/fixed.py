"""Q3 with two small changes, in a copy: a contact taken back comes back weaker than one that was lived, and a lived contact is not read as faint because it is old. tune(.4,1) is the circuit as it was."""
import sys; from pathlib import Path; F_=Path(__file__).resolve().parent; sys.path[:0]=[str(F_),str(F_.parent)]
from discord import *; import tell, speak, world as world_, ctypes as C
LX=C.CDLL(str(F_/'libfix.so')); LX.tune.argtypes=[C.c_float,C.c_float]
old5,oldS=tell.L5,speak.LS
for n in ('make','gone','night','step','rd','count','map_','ties','toll','voices','stood','circle','event'): getattr(LX,n).argtypes=getattr(old5,n).argtypes; getattr(LX,n).restype=getattr(old5,n).restype
LX.speak.argtypes=oldS.speak.argtypes
def use_fixed(on=True):
    for M in (tell,speak,world_): 
        if hasattr(M,'L5'): M.L5=LX if on else old5
    speak.LS=LX if on else oldS
def five(s,cells,sets,rhos):
    use_fixed(); r,kind,base,Q=world(s); out={}
    for k,n in cells:
        for rho in rhos:
            for sc in SC:
                D_=story(np.random.default_rng([s,k,n,int(100*rho)]),Q,sc,k,n,rho)
                for name,(tk,fd) in sets.items():
                    LX.tune(tk,fd); put5(fair=1); m=Mem(A,G,s); m.live(base,8); m.live([],12)
                    for ep in D_: m.live(ep,1); m.live([],4)
                    Z=pulses(dict(Q=[(q['q'],q['g'],'') for q in Q],s=s),m)[:,:,0]
                    out[f'{k}/{n}|{rho}|{sc}|{name}']=[int((y.argmax() if y.max()>0 else -1)==((q['v']+q['d'])%V if sc=='changed' else q['v'])) for y,q in zip(Z,Q)]
    return out
def lives(j):      # the worlds this circuit was built on: the memory's own first answer, right or not, by kind of question
    s,wn,sets=j; use_fixed(); from gain import WORLD; wk=dict(WORLD[wn]); W=world_.real(s,**wk) if 'name' in wk else world_.world(s,**wk); o={}
    for name,(tk,fd) in sets.items():
        LX.tune(tk,fd); m=world_.live(W,fair=1,rest=20); Z=pulses(W,m)[:,:,0]; ok=(Z.argmax(1)==W['y'])&(Z.max(1)>0); o[name]={k:[int(ok[W['c']==k].sum()),int((W['c']==k).sum())] for k in world_.KIND}
    return wn,o
def f5(j): return five(*j)
def show5(R,sets,cells,rhos):
    for rho in rhos:
        print('-- companions differ with chance',rho)
        for name in sets:
            g=lambda sc: np.array([[x[f'{k}/{n}|{rho}|{sc}|{name}'] for k,n in cells] for x in R],float); c,e,q=g('changed'),g('exception'),g('quiet'); b=c*e; w=b.mean((1,2)); print(f'  {name:26s} both {100*b.mean():5.1f} ± {196*w.std(ddof=1)/len(R)**.5:4.1f} | changed {100*c.mean():5.1f} exception {100*e.mean():5.1f} quiet {100*q.mean():5.1f} | '+' '.join(f'{k}/{n}:{100*b[:,i].mean():.0f}' for i,(k,n) in enumerate(cells)),flush=True)
def showL(R,sets):
    from gain import WORLD; T={n:{k:[] for k in world_.KIND} for n in sets}; W_={n:{w:[] for w in WORLD} for n in sets}
    for w,o in R:
        for n in sets:
            for k,(a,b) in o[n].items():
                if b: T[n][k].append(a/b)
            W_[n][w].append(sum(a for a,b in o[n].values())/sum(b for a,b in o[n].values()))
    for n in sets: print(f'  {n:26s} all {100*np.mean([np.mean(x) for x in W_[n].values()]):.1f} | '+' '.join(f'{k} {100*np.mean(x):.1f}' for k,x in T[n].items())+' | '+' '.join(f'{w} {100*np.mean(x):.0f}' for w,x in W_[n].items()),flush=True)
    b=list(sets)[0]
    for n in list(sets)[1:]: d=np.mean([np.array(W_[n][w])-np.array(W_[b][w]) for w in WORLD],0)*100; print(f'     {n} minus {b}: {d.mean():+.1f} ± {1.96*d.std(ddof=1)/len(d)**.5:.1f}')
CELLS=((1,1),(1,3),(2,2),(4,1),(4,3))
if __name__=='__main__':
    lo5,n5,loL,nL=map(int,sys.argv[1:5]); sets=eval(sys.argv[5]); rhos=eval(sys.argv[6]); from gain import WORLD
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        R=list(ex.map(f5,[(lo5+i,CELLS,sets,rhos) for i in range(n5)])); show5(R,sets,CELLS,rhos); print('-- the old worlds, the memory alone',flush=True); RL=list(ex.map(lives,[(loL+i,w,sets) for w in WORLD for i in range(nL)])); showL(RL,sets)
    Path(F_/f'fixed_{lo5}.json').write_text(json.dumps(dict(five=R,lives=RL)))
