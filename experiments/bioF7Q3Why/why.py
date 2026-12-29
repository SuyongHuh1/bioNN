"""Where do the five points go? The same life, the same reader; who is alike and what each remembers are swapped one at a time between the search, the circuit and the truth.
python3 why.py knobs-json first train test world-json [out.pkl]"""
import os, sys, json, pickle; from pathlib import Path; sys.path[:0] = [str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parent.parent/"bioF7Q3Work")]; from world import *; from concurrent.futures import ProcessPoolExecutor
def state(W, m):
    A,G = W['A'],W['G']; F = np.full((A,G),-1); w = np.zeros((A,G)); lit = np.zeros((A,G)); own = np.zeros((A,G),bool)
    for a in range(A):
        for g in range(G):
            c = [(x[2],x[1],x[4]) for x in voices(m,a,g) if x[0] < 0]; own[a,g] = bool(c)
            if not c: c = [(HELD,v,l) for who,v,_,tie,l in stood(m,a,g) if tie == 2]
            if c: w[a,g],F[a,g],lit[a,g] = max(c)
    q = (C.c_int*64)(); f = (C.c_float*64)(); T = []
    for a in range(A): n = L5.ties(m.m.m,a,q,f); T.append({q[i]:f[i] for i in range(n)})
    return F,w,lit,own,T
def alike(B, a, top=20):      # as the search does it, over whatever table it is given
    both = (B[a] >= 0)&(B >= 0); n = both.sum(1); z = (((B == B[a])&both).sum(1)-n/V)/np.sqrt(n+3); z[a] = -9; return z,both
def tell_(W, who, B, new, mine):
    """The search's table, whoever chose the others and wherever their experiences come from. who(a,g) -> [(other, weight)]"""
    M = np.zeros((len(W['Q']),V,7)); M[:,:,:3] = mine
    for i,(a,g,_) in enumerate(W['Q']):
        for b,w in who(a,g):
            v = B[b,g]
            if v >= 0: M[i,v,3] += w; M[i,v,4] += 1; M[i,v,5] = max(M[i,v,5],w); M[i,v,6] += w*new[b,g]
    return M
def one_(j):
    s,wk,k = j; W = world(s,**wk); A,G = W['A'],W['G']; m = live(W,**k); F,w,lit,own,T = state(W,m); B = lastof(W); kind = W['kind']; late = np.zeros((A,G)); [late.__setitem__((a,g),1) for a,g,_ in W['e2']]
    cell = defaultdict(dict); [cell[c].__setitem__(a,x) for a,t in enumerate(T) for c,x in t.items()]
    def mates(a): r = Counter(); [r.__setitem__(b,max(r[b],x*y)) for c,x in T[a].items() for b,y in cell[c].items() if b != a]; return r
    def search(B_):
        def f(a,g): both = (B_[a] >= 0)&(B_ >= 0); both[:,g] = False; n = both.sum(1); z = (((B_ == B_[a])&both).sum(1)-n/V)/np.sqrt(n+3); z[a] = -9; return [(b,max(0,z[b])) for b in np.argsort(-z) if B_[b,g] >= 0][:20]
        return f
    def circuit(a,g): return list(mates(a).items())
    def truth(a,g): return [(b,1.) for b in np.where(kind == kind[a])[0] if b != a and B[b,g] >= 0]
    ex = exact(W); my = np.zeros((len(W['Q']),V,3))
    for i,(a,g,_) in enumerate(W['Q']):
        if F[a,g] >= 0: my[i,F[a,g],0] = w[a,g]; my[i,F[a,g],1] = lit[a,g]; my[i,:,2] = 1
    R = dict(y=W['y'],c=W['c'],S=senses(W)); R['기억 없음'] = none(W)
    for n,who in (('검색이 고름',search(B)),('회로가 묶음',circuit),('참 종류',truth)): R[n+' · 온전한 기록'] = tell_(W,who,B,late,ex); R[n+' · 회로의 기록'] = tell_(W,who,F,lit,my)
    R['검색이 회로의 기록에서 고름 · 회로의 기록'] = tell_(W,search(F),F,lit,my); Vo = [voices(m,a,g) for a,g,_ in W['Q']]; R['회로 그대로'] = dated(W,m,Vo)
    if os.environ.get('WITHCRP'): P_ = together(B,s); np.fill_diagonal(P_,0); R['끝까지 고쳐 가며 가름 · 온전한 기록'] = tell_(W,lambda a,g: [(b,P_[a,b]) for b in np.where(P_[a] > .05)[0]],B,late,ex)
    R['_'] = 0
    R['바랄 수 있는 최대'] = oracle(W)
    ch = np.zeros(G,bool); ch[W['ch']] = True; L = B >= 0; n1 = defaultdict(Counter); [n1[a,g].update([v]) for a,g,v in W['e1']+W['e2']]
    P = [];
    for a in range(A):
        r = mates(a); same = np.sum(kind == kind[a])-1; good = sum(kind[b] == kind[a] for b in r); tw = sum(r.values()); gw = sum(x for b,x in r.items() if kind[b] == kind[a]); P.append((len(T[a]),len(r),good/max(1,len(r)) if r else np.nan,gw/tw if tw else np.nan,good/max(1,same)))
    z = search(B); sp = []; r_ = np.random.default_rng(0)
    for a in r_.permutation(A)[:200]: t = z(a,int(r_.integers(G))); sp.append(np.mean([kind[b] == kind[a] for b,_ in t]))
    P = np.array(P,float); big = [c for c in cell if len(cell[c]) >= 2]; top = {c:Counter(kind[a] for a in cell[c]).most_common(1)[0] for c in cell}; led = Counter(top[c][0] for c in big); K = W['K']
    R['몸'] = {'겪은 것 가운데 회로가 지닌 비율':(F[L] >= 0).mean(),'지닌 것이 마지막 경험과 같음':(F[L&(F >= 0)] == B[L&(F >= 0)]).mean(),'제 접점에 남은 비율(맡기지 않음)':own[L].mean(),'묶음에 하나도 안 든 단서':(P[:,0] == 0).mean(),'단서 하나가 든 묶음':P[:,0].mean(),'같이 묶인 단서':P[:,1].mean(),'같이 묶인 단서 가운데 같은 종류':np.nanmean(P[:,2]),'세기로 단 같은 종류':np.nanmean(P[:,3]),'같은 종류 가운데 같이 묶인 비율':P[:,4].mean(),'검색이 고른 스물 가운데 같은 종류':np.mean(sp),'켜진 묶음':len(cell),'둘 이상 든 묶음':len(big),'묶음의 순도':np.average([top[c][1]/len(cell[c]) for c in big],weights=[len(cell[c]) for c in big]),'종류 하나를 나눠 가진 묶음(둘 이상)':len(big)/K,'아무 묶음도 못 이끈 종류':1-len(led)/K,'단서 하나가 겪은 맥락':L.sum(1).mean(),'비트/경험':m.bits()/len(W['e1']+W['e2'])}
    R['단서'] = P; R['W'] = dict(kind=kind,Q=W['Q'],T=T); return R
def show(R, cut, out=None):
    names = [k for k in R[0] if isinstance(R[0][k],np.ndarray) and R[0][k].ndim == 3]; T = table(R,cut,names=names)
    for k in R[0]['몸']: x = np.array([r['몸'][k] for r in R]); print(f"{k:28s} {x.mean():8.3f}  ± {1.96*x.std(ddof=1)/len(x)**.5:.3f}")
    if out: pickle.dump(dict(T=T,body=[r['몸'] for r in R],P=[r['단서'] for r in R]),open(out,'wb'))
if __name__ == '__main__':
    k = json.loads(sys.argv[1]); lo,a,b = map(int,sys.argv[2:5]); wk = json.loads(sys.argv[5])
    with ProcessPoolExecutor(os.cpu_count()) as ex: R = list(ex.map(one_,[(lo+i,wk,k) for i in range(a+b)]))
    show(R,a,sys.argv[6] if len(sys.argv) > 6 else None)
