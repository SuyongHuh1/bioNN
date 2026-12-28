"""Groups of 8 in each face, three times the experience. What do the bundles look like, and where does the right answer get lost?"""
from worlds import *
def g(j):
    w,kn,s = j; x = make(s,{**w,'faces':1}); m = Local(x['A'],x['G'],x['width'],s,**{**NEW,**kn}); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); T = dict(x['seen']+x['new']); G = x['G']; H = G//2; A = x['A']; met = {p for p,_ in x['seen']}; tab = Table(x['ep'])
    ids = {}; F = [ids.setdefault(('f',)+tuple(T.get((a,h)) for h in range(H)),len(ids)) for a in range(A)]; K_ = [ids.setdefault(('b',)+tuple(T.get((a,h)) for h in range(H,G)),len(ids)) for a in range(A)]
    B = m.bundles(); o,wt = m.look(); say = defaultdict(lambda: defaultdict(set)); R = {}
    for z,v in zip(o,wt):
        if z[0] >= A and v > 8: say[int(z[0])-A][int(z[3])].add(((7,21)[z[2]],int(z[4]),int(z[5])))
    top = lambda L,M: Counter(L[a] for a in M).most_common(1)[0]; kind = Counter(); mem = Counter(); own = [set() for _ in range(A)]
    for q,M in B.items():
        a_,b_ = top(F,M)[1]/len(M),top(K_,M)[1]/len(M); k = '조합' if a_ > .8 and b_ > .8 else '앞만' if a_ > .8 else '뒤만' if b_ > .8 else '섞임'; k += '(1~3명)' if len(M) < 4 else ''; kind[k] += 1; mem[k] += len(M)
        for a in M: own[a].add(q)
    combos = {(F[a],K_[a]) for a in range(A)}; have = {(top(F,M)[0],top(K_,M)[0]) for M in B.values() if top(F,M)[1] > .8*len(M) and top(K_,M)[1] > .8*len(M)}
    n = len(x['new']); C_ = Counter()
    for (a,g_),e in x['new']:
        r = m.read(a,g_); ok = r == {(e[0],str(e[1]),str(e[2]))}; C_['표 맞음'] += tab.new(a,g_) == e
        if ok: C_['맞음'] += 1; continue
        half = range(H) if g_ < H else range(H,G); k = sum((a,h) in met for h in half); mine = [q for q in own[a] if say[q][g_]]
        C_['틀림: 그 얼굴 경험 없음' if not k else '틀림: 말하는 묶음 없음' if not mine else '틀림: 맞는 묶음도 있음' if any(e in say[q][g_] for q in mine) else '틀림: 내 조합의 묶음이 없음' if (F[a],K_[a]) not in have else '틀림: 내 조합의 묶음은 있는데 안 듦' if not any(top(F,B[q])[0] == F[a] and top(K_,B[q])[0] == K_[a] for q in own[a]) else '틀림: 제 조합 묶음이 틀리게 앎'] += 1
    return {**{'묶음 수 '+k:v for k,v in kind.items()},**{'든 단서 '+k:v for k,v in mem.items()},'조합 가운데 묶음이 있는 것 %':100*len(have & combos)/len(combos),**{k:100*v/n for k,v in C_.items()}}
def show(cols, S):
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(g,[(w,k,s) for _,w,k in cols for s in S])); N = len(S)
    Z = [R[N*i_:N*i_+N] for i_ in range(len(cols))]; keys = sorted({k for r in R for k in r}); print(' '*40+''.join(f'{n:>13s}' for n,_,_ in cols)); [print(f'{k:40s}'+''.join(f"{st.mean(r.get(k,0) for r in z):13.1f}" for z in Z)) for k in keys]
if __name__ == '__main__': show([('K4 앞',{},dict(ref=2,sheet=0,pure=0,alone=0)),('K4 고침',{},{}),('K8 앞',dict(K=8),dict(ref=2,sheet=0,pure=0,alone=0)),('K8 고침',dict(K=8),{})],range(int(sys.argv[1]),int(sys.argv[1])+4))
