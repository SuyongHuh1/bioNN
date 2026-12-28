"""Every exam this line of work has set, all of them sat by the one circuit with the one setting."""
from one import *
import importlib.util
BY = HERE.parent
def load(name, path, *extra):
    old = dict(sys.modules); p0 = sys.path[:]; [sys.path.insert(0,str(BY/e)) for e in (path.split('/')[0],*extra)]
    for m in ('run','net','world','life','measure','battery','plan'): sys.modules.pop(m,None)
    sp = importlib.util.spec_from_file_location(name,BY/path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); sys.path[:] = p0
    for a in ('run','net','world','life','measure','battery'):
        sys.modules.pop(a,None)
        if a in old: sys.modules[a] = old[a]
    return m
W0 = load('world0','bioF7Q3Scale/world.py'); C2 = load('core2run','bioF7Q3Core2/run.py')
KEY = {'기준':{},'우연30·밤20':dict(chance=.3,naps=20),'붐빔우연':dict(gap=0,chance=.2),'옮김':dict(move=.3),'무리12':dict(K=12),'얼굴K8':dict(faces=1,K=8),'얼굴K4':dict(faces=1)}
class Rest(One):
    """The older worlds call the night from outside: four times while living and once at the end."""
    def rest(s, *k): s.nap(1)
class Liar(dict):
    def __init__(s, truth, p, seed): super().__init__(truth); s.p, s.r = p, random.Random(seed*7+9)
    def __getitem__(s, k): return (s.r.choice((7,21)),str(s.r.randrange(16)),str(s.r.randrange(8))) if s.r.random() < s.p else super().__getitem__(k)
def lie(j):
    """Q3-Steady: the right answer over the last quarter of life, looked at forty times."""
    s,p,rule,k = j; W1 = W0.world(s,512,8,4,.6,rule); m = Rest(512,8,s,**k); L = dict(W1,truth=Liar(W1['truth'],p,s),times={q:8 for q in W1['times']}); n = 8*len(W1['times'])*11.5; P = random.Random(s).sample(list(W1['times']),300); H = []; old = m.step; marks = {int(n*(.74+.25*i/40)) for i in range(40)}; c = [0]
    def step(*a):
        old(*a); c[0] += 1
        if c[0] in marks: H.append(100*sum(m.read(*x) == {W1['truth'][x]} for x in P)/len(P))
    m.step = step; W0.live([m],L,s,lambda i: m.nap(1)); return st.mean(H),min(H)
def turn(j):
    """Q3-Steady: two of eight contexts change for every group. The new answer after meeting it once more."""
    s,A,k = j; W1 = W0.world(s,A,8,4,.6,'rule'); r = random.Random(s); ev = lambda: (r.choice((7,21)),str(r.randrange(16)),str(r.randrange(8))); [ev() for _ in range(4)]; alt = {(q,g):ev() for q in range(4) for g in ('2','5')}; T = {p:alt[W1['grp'][int(p[0])],p[1]] if p[1] in '25' else e for p,e in W1['truth'].items()}
    m = Rest(A,8,s,**k); W0.live([m],W1,s,lambda i: m.nap(1)); W0.live([m],dict(W1,truth=T,times={p:1 for p in W1['times']}),s+1,lambda i: m.nap(1),1); C_ = [p for p in W1['times'] if p[1] in '25']; return (100*sum(m.read(*p) == {T[p]} for p in C_)/len(C_),)
def odd(j):
    """Q3-Steady: one pair in ten breaks its group's rule. How often is it right, by how many times it was met?"""
    s,k = j; X = W0.world(s,512,8,4,.6,'rule',exc=.1); P = W0.world(s,512,8,4,.6,'rule')['truth']; m = Rest(512,8,s,**k); W0.live([m],X,s,lambda i: m.nap(1)); m.nap(1); c,n = Counter(),Counter()
    for p,q in X['times'].items(): z = (X['truth'][p] != P[p],q); n[z] += 1; c[z] += m.read(*p) == {X['truth'][p]}
    return tuple(100*c[z]/n[z] for z in [(True,q) for q in (1,2,3,4)]+[(False,1)])
def bundle(j):
    """Q3-Bundle: how many bits does an experience cost, and is it all still there?"""
    s,A,G,K,rule,exc,k = j; W = W0.world(s,A,G,K,.6,rule,exc=exc); T = W['truth']; m = Rest(A,G,s,**k); W0.live([m],W,s,lambda i: m.nap(1)); m.nap(1); n = len(W['times']); P = list(W['times']); un = [p for p in T if p not in W['times']]; h = [m.tell(*p) for p in un]; se = [m.tell(*p) for p in P]; c = m.count(); true_ = len({(p[1],T[p]) for p in P})
    return dict(bits=sum(m.bits().values())/n,index=index_bits(A,G,n,true_)/n,seen=100*sum(a == {T[p]} for (a,_),p in zip(se,P))/n,new=100*sum(a == {T[p]} for (a,_),p in zip(h,un))/len(un),wrong=100*sum(bool(a) and a != {T[p]} for (a,_),p in zip(h,un))/len(un),lived=100*sum(b for _,b in se)/n,rel=100*sum(not b for _,b in h)/len(un),con=c['제접점']+c['낱말']+c['가입'],n=n,cells=c['굳음'])
class Core2One(One):
    def __init__(s, seed, **k): super().__init__(84,2,seed,**k); s.t = 0
    def step(s, a=(), g=(), b=(), y=()): super().step(*[([x] if isinstance(x,(str,int)) else x) for x in (a,g,b,y)]); s.t += 1
    def spikes(s, a, g): return [(d,0,b,y) for d,b,y in s.read(a,g)]
def core2(j):
    """Q3-Core2: everything that followed, two things as often as one, with no rule to lean on. Whole list right after 1, 2, 4, 8 meetings."""
    s,n,mm,noise,drop,k = j; D = C2.data(s); m = Core2One(s,**k); r = random.Random(s+5000); o = []
    for rep in range(1,9):
        rows = D[:]; r.shuffle(rows); C2.play(m,rows,r,n,mm,noise,drop); m.nap(1)
        if rep in (1,2,4,8): o.append(C2.score(m,D)[0])
    return tuple(o)
def key(j): w,k,s = j; return grow1((w,k,s))
