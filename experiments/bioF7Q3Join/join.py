"""Q3-Join: python side. names of settings, the two exams (the eight worlds of the repository; exception or change), and a check of the port against Q3-Vec's own csv."""
import sys,os,csv,json,ctypes as C; from pathlib import Path; J_=Path(__file__).resolve().parent; B_=os.environ.setdefault('BIONN',str(Path(__file__).resolve().parents[2]))+'/experiments/'; sys.path[:0]=[str(J_),str(J_.parent/'bioF7Q3Change/fix'),B_+'bioF7Q3Vec']
from fixed import *; import devmix as dm, devcheck as dc, lifemix as lm; from gain import WORLD; import warnings; warnings.filterwarnings('ignore')
LJ=C.CDLL(str(J_/'libjoin.so')); LJ.make.restype=LJ.copy_.restype=C.c_void_p; LJ.make.argtypes=[C.c_int,C.c_int,C.c_int,C.c_void_p]; LJ.copy_.argtypes=[C.c_void_p,C.c_int]; LJ.gone.argtypes=[C.c_void_p]; LJ.live.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int]; LJ.out.argtypes=LJ.count.argtypes=[C.c_void_p,C.c_void_p]
KEY=('D','lr','ud','wd','co','let','dn','up','fade','U','R','pool','gate','hold','hum','flush','race','margin','jit','half','sureg','own','grain','down','theta','back','backg','age','dev','lev','nu','nd','skew','c2c','d2d','off','offs','rho','bias','vg','slip','beta','free','wander','readb','act','all','skip','shock','sure_','wipe'); assert len(KEY)==LJ.size_()
VEC=dict(D=48,lr=.1,ud=.06,wd=.06,co=.05,let=.65,dn=1/6,up=1/12,fade=.1,U=2,R=1.5,pool=2,gate=.3,hold=0,hum=.3,flush=.3,race=0,margin=1.5,jit=.1,half=.5,sureg=1.,own=0,grain=.4,down=.25,theta=.2,back=0,backg=.3,age=1,bias=0,vg=0,slip=0,beta=1,free=0,wander=0,readb=0,act=0,all=0,skip=0,shock=0,sure_=0,wipe=0)
def devk(d): v=dm.real(d); return dict(dev=0,lev=1,nu=0,nd=0,skew=1,c2c=0,d2d=0,off=0,offs=0,rho=0) if v is None else dict(dev=1,**{k:v[k] for k in ('lev','nu','nd','skew','c2c','d2d','off','offs','rho')})
class Join:
    def __init__(s,A,G,seed,d='ideal',p=None,**k):
        s.A,s.G=A,G
        if p is not None: s.p=p; return
        q={**VEC,**devk(d),**k}; s.p=LJ.make(A,G,seed%(2**31-1),(C.c_float*len(KEY))(*[q[x] for x in KEY]))
    def copy(s,seed=0): return Join(s.A,s.G,0,p=LJ.copy_(s.p,seed))
    def __del__(s): LJ.gone(s.p)
    def live(s,ep,naps): e=np.array([(a,g,y) for a,g,y in ep],np.int32).reshape(-1); LJ.live(s.p,e.ctypes.data,len(ep),naps); return s
    def out(s): o=np.zeros(s.A*s.G,np.int32); LJ.out(s.p,o.ctypes.data); return o.reshape(s.A,s.G)
    def count(s): o=np.zeros(4); LJ.count(s.p,o.ctypes.data); return o
DEV=dc.DEVS; KIND=dc.KIND
def life(j):      # the eight worlds, by kind of question
    w,s,devs,sets=j; v=WORLD[w]; W=lm.qw.real(s,**v) if 'name' in v else lm.qw.world(s,**v); ag=np.array([(a,g) for a,g,_ in W['Q']]); o={}
    for d in devs:
        for n,k in sets.items(): m=Join(W['A'],W['G'],s+1,d,**k); m.live(W['e1'],8).live([],20).live(W['e2'],2).live([],4); P=m.out()[ag[:,0],ag[:,1]]==W['y']; o[d+'|'+n]=[100*P[W['c']==q].mean() if (W['c']==q).any() else np.nan for q in KIND]+[m.count()[2]/(W['A']*48+2*W['G']*4*48)]
    return w,s,o
CE3=((1,1),(2,2),(4,3))
def exam(j):      # exception or change; the stories of fix/
    s,devs,sets,rhos=j; r,kind,base,Q=world(s); o={}
    for d in devs:
        for x,k in sets.items():
            m0=Join(A,G,s+1,d,**k); m0.live(base,8).live([],12)
            for a_,b_ in CE3:
                for rho in rhos:
                    for sc in SC:
                        m=m0.copy(a_*7+b_)
                        for ep in story(np.random.default_rng([s,a_,b_,int(100*rho)]),Q,sc,a_,b_,rho): m.live(ep,1).live([],4)
                        P=m.out(); o[f'{d}|{x}|{a_}/{b_}|{rho}|{sc}']=[int(P[q['q'],q['g']]==((q['v']+q['d'])%V if sc=='changed' else q['v'])) for q in Q]
    return o
def pool(f,J,n=None):
    with ProcessPoolExecutor(n or os.cpu_count()) as ex: return list(ex.map(f,J))
def showlife(R,devs,sets,base=None):
    M={}
    for w,s,o in R:
        for k,x in o.items(): M.setdefault(k,{}).setdefault(w,[]).append(x)
    M={k:np.array([v[w] for w in v]) for k,v in M.items()}
    for d in devs:
        for n in sets:
            x=M[d+'|'+n]; t=np.nanmean(x[:,:,:5],2).mean(0); s=f'  {d:14s} {n:26s} all {t.mean():5.1f} | '+' '.join(f'{c} {v:.1f}' for c,v in zip(KIND,np.nanmean(np.nanmean(x[:,:,:5],1),0)))+f' | writes {x[:,:,5].mean():.0f}'
            if base and n!=base: z=t-np.nanmean(M[d+'|'+base][:,:,:5],2).mean(0); s+=f' | {z.mean():+.1f} ± {1.96*z.std(ddof=1)/len(z)**.5:.1f}'
            print(s,flush=True)
    return M
def showexam(R,devs,sets,rhos):
    for d in devs:
        for n in sets:
            s=f'  {d:14s} {n:26s}'
            for rho in rhos: g=lambda sc: np.array([[w[f'{d}|{n}|{a_}/{b_}|{rho}|{sc}'] for a_,b_ in CE3] for w in R],float); c,e,q=g('changed'),g('exception'),g('quiet'); b=c*e; t=b.mean((1,2)); s+=f' | {rho}: both {100*b.mean():5.1f} ± {196*t.std(ddof=1)/len(R)**.5:.1f} (ch {100*c.mean():.0f} ex {100*e.mean():.0f} qu {100*q.mean():.0f}; '+' '.join(f'{100*b[:,i].mean():.0f}' for i in range(3))+')'
            print(s,flush=True)

# the circuit parts of Q3-Vec 8: one shared circuit for the four answers, mirrors, leaking traces
TAIL=dict(bias=.12,vg=.05,slip=.1,free=1.2,wander=.1); CIRC=dict(TAIL,own=4)
import circ
def life2(j):      # the eight worlds with every cell counted, and the three made ones; as circcheck.py scores them
    w,s,devs,sets=j; big=w in ('same','traits','face'); o={}
    if big: W=lm.make(w,s); sc=lambda P: lm.score(W,P)
    else:
        v=WORLD[w]; W=lm.qw.real(s,**v) if 'name' in v else lm.qw.world(s,**v); K=circ.cats(W); ex=[(a,g,W['Z'][a,g]) for a,g,k in W['Q'] if k=='예외']
        def sc(P): r=[100*(P==W['Z'])[k].mean() if k.any() else np.nan for k in K]; r[2]=100*np.mean([P[a,g]==y for a,g,y in ex]) if ex else np.nan; return r
    for d in devs:
        for n,k in sets.items(): m=Join(W['A'],W['G'],s+1,d,**k); m.live(W['e1'],8).live([],20).live(W['e2'],2).live([],4); c=m.count(); D_={**VEC,**k}['D']; o[d+'|'+n]=list(sc(m.out()))+[c[2]/(W['A']*D_+2*W['G']*4*D_)]
    return w,s,o
ci=lambda z: f'{np.nanmean(z):+.1f} ± {1.96*np.nanstd(z,ddof=1)/np.isfinite(z).sum()**.5:.1f}'
def table2(R):
    M={}
    for w,s,o in R:
        for k,x in o.items(): M.setdefault(k,{}).setdefault(w,[]).append(x)
    return M
def small(M,k): return np.array([M[k][w] for w in WORLD])      # world, seed, kind
def show2(R,devs,sets,base):
    M=table2(R); T=lambda d,n: np.nanmean(small(M,d+'|'+n)[:,:,:5],2).mean(0)
    for d in devs:
        for n in sets:
            x=small(M,d+'|'+n); s=f'  {d[:6]:7s}{n:26s} all {T(d,n).mean():5.1f} | '+' '.join(f'{c} {v:.1f}' for c,v in zip(KIND,np.nanmean(np.nanmean(x[:,:,:5],1),0)))+f' | writes {x[:,:,5].mean():.0f}'
            s+=' || '+' | '.join(f'{k} '+' '.join(f'{v:.1f}' for v in np.mean(M[d+'|'+n][k],0)[[1,2,4]]) for k in ('same','traits','face') if k in M[d+'|'+n]); s+='' if n==base else ' || '+ci(T(d,n)-T(d,base)); print(s,flush=True)
    return M
