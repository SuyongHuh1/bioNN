"""One set of tests for both: the circuit of cells (local) and the code it replaces (code = Q3-Steady)."""
import sys, time, random, statistics as st
from concurrent.futures import ProcessPoolExecutor
from net import *
sys.path.insert(0,str(H.parent/'bioF7Q3Steady')); import steady as old
from world import world, live
ARMS = dict(code='코드 (Q3-Steady)', cell='차례표 (Q3-Local)', prev='앞 회로 (Q3-Volt)', volt='새 규칙', nodrain='풀림 뺌', nobarely='간신히 뺌', nofine='묶음 반 칸 뺌', real='새 규칙, 실제에 가깝게', rougher='전압, 더 거침', coderough='코드, 거침')
KN = dict(cell=dict(volt=0,tau=8000,wake=0,shed=0,echo=0), prev=dict(wake=0,shed=0,echo=0), volt={}, nodrain=dict(drain=0), nobarely=dict(born=5), nofine=dict(mstep=1), real=dict(fail=.1,shake=.3,spread=.3,lose=.05,off=.01,rho=.001), rougher=dict(fail=.2,shake=.5,spread=.5,lose=.15,off=.03,rho=.001))
class Net:
    def __init__(s, arm, A, G, width, seed, **kw):
        s.code = arm[:4] == 'code'; s.bad = []; s.A,s.G,s.width = A,G,width
        s.m = old.make('steady' if arm == 'code' else 'rough')((7,21),(1,1),0,seed,width) if s.code else Local(A,G,width,seed,**{**KN.get(arm,{}),**kw})
    def step(s,*k,**q): s.m.step(*k,**q)
    def read(s,a,g): return s.m.read(a,g)
    def nap(s): s.m.nap(); s.bad += old.audit_steady(s.m) if s.code else audit(s.m)
    def done(s):
        s.nap()
        if s.code: old.fade(s.m) if hasattr(old,'fade') else None
    def bundles(s): return {q:{int(a) for a in v} for q,v in s.m.mem.items()} if s.code else s.m.bundles()
    def weigh(s,N):
        if not s.code: return weigh(s.m,N)
        m = s.m; nq = sum(k[2][0] == 'Q' for k in m.str); return dict(직접=len(m.str)-nq,묶음접점=nq,묶음=len(m.mem),비트=bits(s.A,s.G,s.width,len(m.str)-nq,nq,len(m.bun),len(m.mem),len(m.cells),sum(len(c['g']) for c in m.cells.values()),N))
def audit(m):
    """From outside: every contact sits on a branch with a context and a pair with B and Y, strengths are in range, bundles have members and members are cues."""
    o,w = m.look(); bad = []; say = lambda ok,t: ok or bad.append(t); q = o[:,0] >= m.A
    say((o[:,3:] >= 0).all(),'contact on a blank branch'); say(((w > 0)&(w <= np.where(q,16,8))).all(),'strength out of range'); say(len({(x[0],x[1],x[2]) for x in o}) == len(o),'same contact twice')
    say(all(len(set(v)) == 1 for v in _by(o,[1],[4,5]).values()),'pair with two outcomes'); say(all(len(set(v)) == 1 for v in _by(o,[1,2],[3]).values()),'branch with two contexts'); say({int(x)-m.A for x in o[q,0]} <= set(m.bundles()),'contacts of a bundle nobody is in'); return bad
def _by(o,k,v):
    d = defaultdict(list)
    for x in o: d[tuple(x[k])].append(tuple(x[v]))
    return d
W = {'무리 4, 단서 256':(256,8,4,.6,'rule',32,0),'무리 4, 단서 1024':(1024,8,4,.6,'rule',64,0),'무리 64, 단서 1024':(1024,8,64,.6,'rule',64,0),'규칙 없음, 단서 1024':(1024,8,4,.6,'none',512,0),'맥락 128':(64,128,4,.6,'rule',64,0),'예외 10%':(1024,8,4,.6,'rule',128,.1),'겪은 비율 30%':(1024,8,4,.3,'rule',64,0),'무리 4, 단서 4096':(4096,8,4,.6,'rule',128,0),'무리 4, 단서 16384':(16384,8,4,.6,'rule',256,0),'무리 64, 단서 16384':(16384,8,64,.6,'rule',256,0)}
def calm(job):
    arm,seed,(A,G,K,frac,rule,width,exc),kw = job; X = world(seed,A,G,K,frac,rule,exc=exc); T = X['truth']; m = Net(arm,A,G,width,seed,**kw); t0 = time.time(); live([m],X,seed,lambda i: m.nap()); m.done(); P = list(X['times']); un = [x for x in T if x not in X['times']]; r = [m.read(*x) for x in un]
    B = m.bundles(); return dict(ok=100*sum(m.read(*x) == {T[x]} for x in P)/len(P),new=100*sum(a == {T[x]} for a,x in zip(r,un))/len(un),wrong=100*sum(bool(a) and a != {T[x]} for a,x in zip(r,un))/len(un),pure=100*sum(max(Counter(X['grp'][a] for a in v).values()) for v in B.values())/max(1,sum(map(len,B.values()))) if rule == 'rule' else float('nan'),bad=len(m.bad),sec=time.time()-t0,**m.weigh(len(P)))
def lie(job):
    arm,seed,p,rule,kw = job; X = world(seed,512,8,4,.6,rule); T = X['truth']; m = Net(arm,512,8,64 if rule == 'rule' else 512,seed,**kw); Y = dict(X,truth=old.base.Liar(T,p,seed),times={k:8 for k in X['times']}); n = 8*len(X['times'])*11.5; P = random.Random(seed).sample(list(X['times']),300); H_ = []; marks = {int(n*(.74+.25*i/40)) for i in range(40)}; c = [0]
    class Eye:
        def step(s,*k,**q):
            m.step(*k,**q); c[0] += 1
            if c[0] in marks: H_.append(100*sum(m.read(*x) == {T[x]} for x in P)/len(P))
    live([Eye()],Y,seed,lambda i: m.nap()); return dict(ok=st.mean(H_),low=min(H_),bad=len(m.bad),con=m.weigh(1)['직접'])
def turn(job):
    arm,seed,kw = job; A = 1024; X = world(seed,A,8,4,.6,'rule'); r = random.Random(seed); [(r.choice((7,21)),r.randrange(16),r.randrange(8)) for _ in range(4)]; T = dict(X['truth']); ch = {'2','5'}; alt = {(k,g):(r.choice((7,21)),str(r.randrange(16)),str(r.randrange(8))) for k in range(4) for g in sorted(ch)}
    for p in T:
        if p[1] in ch: T[p] = alt[X['grp'][int(p[0])],p[1]]
    m = Net(arm,A,8,64,seed,**kw); live([m],X,seed,lambda i: m.nap()); C_ = [p for p in X['times'] if p[1] in ch]; K = [p for p in X['times'] if p[1] not in ch]; out = []; f = lambda P,V: 100*sum(m.read(*p) == {V[p]} for p in P)/len(P)
    for rep in range(3): live([m],dict(X,truth=T,times={p:1 for p in X['times']}),seed+rep+1,lambda i: m.nap(),1); out.append((f(C_,T),f(C_,X['truth']),f(K,T)))
    return dict(one=out[0][0],old=out[0][1],keep=out[0][2],two=out[1][0],three=out[2][0],bad=len(m.bad))
def odd(job):
    arm,seed,kw = job; X = world(seed,512,8,4,.6,'rule',exc=.1); Q = world(seed,512,8,4,.6,'rule')['truth']; m = Net(arm,512,8,64,seed,**kw); live([m],X,seed,lambda i: m.nap()); m.done(); c = Counter(); n = Counter()
    for p,k in X['times'].items(): z = ('x' if X['truth'][p] != Q[p] else 'o')+str(k); n[z] += 1; c[z] += m.read(*p) == {X['truth'][p]}
    return dict({z:100*c[z]/n[z] for z in n},bad=len(m.bad))
def table(name, fn, jobs, arms, ex, keys):
    print('\n==',name); B = None
    for a,kw in arms:
        R = list(ex.map(fn,jobs(a,kw))); B = B or R; g = lambda k: (lambda d: f"{st.mean(d):+.2f}±{st.stdev(d)/len(d)**.5:.2f}")([x[k]-y[k] for x,y in zip(R,B)])
        print(f"{ARMS[a]+(' '+str(kw) if kw else ''):18s} 검수 {sum(r['bad'] for r in R)} | "+' '.join(f"{n} {st.mean(r[k] for r in R):.1f}"+(f" ({g(k)})" if R is not B and z else '') for k,n,z in keys),flush=True)
def everything(lo, N, arms, pick, hard=True):
    S = range(lo,lo+N)
    with ProcessPoolExecutor(2) as ex:
        if hard:
            for rule in ('rule','none'): table(f'30%는 다른 일이 따라옴, 단서 512, {rule}',lie,lambda a,kw: [(a,s,.3,rule,kw) for s in S],arms,ex,[('ok','후반 평균',1),('low','가장 낮을 때',0),('con','제 접점',0)])
            table('규칙이 바뀜, 단서 1024',turn,lambda a,kw: [(a,s,kw) for s in S],arms,ex,[('one','한 번 뒤 새 답',1),('old','옛 답',0),('keep','그대로인 곳',0),('two','두 번',0),('three','세 번',0)])
            table('진짜 예외 10%, 단서 512',odd,lambda a,kw: [(a,s,kw) for s in S],arms,ex,[(z+str(k),n+f' {k}번',z == 'x' and k == 2) for z,n in (('x','예외'),('o','보통')) for k in (1,2,3,4)])
        for w in pick: table(w,calm,lambda a,kw: [(a,s,W[w],kw) for s in S],arms,ex,[('ok','정답',1),('new','새 조합',1),('wrong','오답',1),('비트','비트',1),('직접','제 접점',0),('묶음접점','묶음 접점',0),('묶음','묶음',0),('pure','순도',0),('sec','초',0)])
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2]); arms = eval(sys.argv[3]) if sys.argv[3][0] == '[' else [(a,{}) for a in sys.argv[3].split(',')]; everything(lo,N,arms,[list(W)[int(i)] for i in sys.argv[4].split(',')] if sys.argv[4] else [],len(sys.argv) < 6)
