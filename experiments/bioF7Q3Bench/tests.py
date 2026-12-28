"""Nine tests. Each takes a seed and gives {(line, rival): score}."""
from worlds import *; from rivals import *
P100 = lambda x: 100*float(np.mean(x)) if len(x) else float('nan')
def rows(A, G, K, r, vals=128): f = r.integers(0,vals,(K,G)); g = r.integers(0,K,A); return f[g],f,g      # K = A and g = arange gives no rule at all
def rand(A, G, r, vals=256): return r.integers(0,vals,(A,G))
class Tab:
    """A plain table. last: newest wins. count: most often wins."""
    def __init__(s): s.h = defaultdict(list)
    def live(s, ep): [s.h[a,g].append(v) for a,g,v in ep]; return s
    def last(s, a, g): return s.h[a,g][-1] if s.h.get((a,g)) else -1
    def count(s, a, g): h = s.h.get((a,g)); return Counter(reversed(h)).most_common(1)[0][0] if h else -1
def kin(top, cells):      # the table that asks its neighbours: battery.Table over single values
    by = defaultdict(dict); at = defaultdict(set); [(by[a].__setitem__(g,v),at[g,v].add(a)) for (a,g),v in top.items()]; out = []
    for a,g in cells:
        c = Counter(x for h,e in by[a].items() for x in at[h,e] if x != a); v = Counter()
        for x,k in c.items():
            if k >= 2 and g in by[x]:
                foe = sum(1 for h,e in by[a].items() if h in by[x] and by[x][h] != e)
                if k-2*foe > 0: v[by[x][g]] += k-2*foe
        out.append(v.most_common(1)[0][0] if v else -1)
    return np.array(out)
def mix(ep, seed): random.Random(seed*5+1).shuffle(ep); return ep
def t1(s):
    """Any key, any value. N of them, a fifth of the keys never written."""
    R = {}
    for N in (512,2048,8192):
        r = np.random.default_rng(s+N); A,G = N//8,10; X = rand(A,G,r); M = r.random(X.shape) < .2; w = list(zip(*np.where(~M))); u = list(zip(*np.where(M))); n = len(w)
        for t in (1,3):
            m = Mem(A,G,s); m.live(mix([(int(a),int(g),int(X[a,g])) for a,g in w]*t,s),8); m.live([],2); R[f'임의의 짝 {N}개, {t}번 적음','회로'] = P100(ask(m,w) == X[~M]); q = [m.ask(a,g) for a,g in u]; R[f'안 적은 열쇠에 답함, {N}개, {t}번','회로'] = P100([v is not None for v,_ in q]); R[f'안 적은 열쇠를 겪었다고 함, {N}개, {t}번','회로'] = P100([l for _,l in q]); B = m.bits(); R[f'임의의 짝 {N}개, {t}번 적음, 비트','회로'] = B/n
        D = max(256,int(B/math.ceil(math.log2(2*math.sqrt(n)+2)))); rr = np.random.default_rng(s); Ka = rr.choice([-1,1],(A,D)).astype(np.int8); Kg = rr.choice([-1,1],(G,D)).astype(np.int8); Kv = rr.choice([-1,1],(256,D)).astype(np.int8); S = np.zeros(D,np.float32)
        for a,g in w: S += Ka[a]*Kg[g]*Kv[X[a,g]]
        q = [w[i] for i in rr.permutation(n)[:400]]; h = [int((Kv@(S*Ka[a]*Kg[g])).argmax()) == X[a,g] for a,g in q]
        R[f'임의의 짝 {N}개, 3번 적음','같은 비트의 초차원 메모리'] = P100(h)
        for t in (1,3): R[f'임의의 짝 {N}개, {t}번 적음','표'] = 100.; R[f'안 적은 열쇠에 답함, {N}개, {t}번','표'] = 0.; R[f'임의의 짝 {N}개, {t}번 적음, 비트','표'] = index_bits_(A,G,n,len({(g,X[a,g]) for a,g in w}))
    return R
index_bits_ = lambda A,G,n,F: one.index_bits(A,G,n,F)/n
def t2(s):
    """Bits for one experience, and what is still right."""
    R = {}; r = np.random.default_rng(s)
    def sparse(X, M): return M
    W = {'임의의 짝 (단서 1024, 맥락 8)':(rand(1024,8,r),r.random((1024,8)) < .4),'무리 4 (단서 1024, 맥락 8)':(rows(1024,8,4,r)[0],r.random((1024,8)) < .4),'무리 4, 드문 열쇠 (단서 1024, 맥락 128)':(rows(1024,128,4,r)[0],r.random((1024,128)) > .1)}
    for n in ('mushroom','soybean'): X,V = table(n,s); W[SETS[n]] = (X,r.random(X.shape) < .2)
    for n,(X,M) in W.items():
        Y = np.where(M,-1,X); w = list(zip(*np.where(~M))); k = len(w); m = life(Y,s,3,14); vb = math.ceil(math.log2(X.max()+2)); R[n,'회로'] = m.bits()/k; R[n,'촘촘한 색인'] = index_bits_(*X.shape,k,len({(g,X[a,g]) for a,g in w})); R[n,'빈칸까지 적는 표'] = X.size*vb/k
        raw = [(Y+1).astype(np.int16).tobytes(),(Y.T+1).astype(np.int16).tobytes()]; key = np.array([a*X.shape[1]+g for a,g in w]); sp = np.diff(key,prepend=0).astype(np.uint16).tobytes()+np.array([X[a,g] for a,g in w],np.int16).tobytes(); R[n,'압축 파일 (xz, 가장 작은 꼴)'] = 8*min(len(lzma.compress(b,preset=9)) for b in raw+[sp])/k
        q = [w[i] for i in np.random.default_rng(s).permutation(k)[:4000]]; R[n+', 겪은 것 정답','회로'] = P100(ask(m,q) == np.array([X[a,g] for a,g in q]))
    return R
def t3(s):
    """Writing over, and writes that are wrong."""
    R = {}
    for kind in ('임의','무리 4'):
        r = np.random.default_rng(s+7); A,G = 256,8; X = rand(A,G,r) if kind == '임의' else rows(A,G,4,r)[0]; c = [(a,g) for a in range(A) for g in range(G)]; ch = [c[i] for i in r.permutation(len(c))[:len(c)//4]]; Z = X.copy()
        for a,g in ch: Z[a,g] = (Z[a,g]+1+r.integers(0,100))%128
        same = [p for p in c if p not in set(ch)]; v = lambda Q,P: np.array([Q[p] for p in P])
        for t in (1,2,3):
            e1 = mix([(a,g,int(X[a,g])) for a,g in c]*3,s); e2 = mix([(a,g,int(Z[a,g])) for a,g in ch]*t,s+1); m = Mem(A,G,s); m.live(e1,6); m.live(e2,2); m.live([],2); T = Tab().live(e1).live(e2)
            R[f'{kind}: 네 칸에 하나를 고쳐 {t}번 적은 뒤, 고친 칸','회로'] = P100(ask(m,ch) == v(Z,ch)); R[f'{kind}: 네 칸에 하나를 고쳐 {t}번 적은 뒤, 그대로인 칸','회로'] = P100(ask(m,same) == v(X,same))
            for n,f in (('표, 마지막 것',T.last),('표, 많은 것',T.count)): R[f'{kind}: 네 칸에 하나를 고쳐 {t}번 적은 뒤, 고친 칸',n] = P100([f(*p) == Z[p] for p in ch]); R[f'{kind}: 네 칸에 하나를 고쳐 {t}번 적은 뒤, 그대로인 칸',n] = P100([f(*p) == X[p] for p in same])
        for p in (.1,.3): 
            e = mix([(a,g,int(X[a,g]) if r.random() >= p else int(r.integers(0,128))) for a,g in c for _ in range(5)],s); m = Mem(A,G,s); m.live(e,8); m.live([],2); T = Tab().live(e); L = f'{kind}: 다섯 번 적되 {int(p*100)}%가 틀림'; R[L,'회로'] = P100(ask(m,c) == v(X,c)); R[L,'표, 마지막 것'] = P100([T.last(*q) == X[q] for q in c]); R[L,'표, 많은 것'] = P100([T.count(*q) == X[q] for q in c])
    return R
def t4(s):
    """A share of all devices dies. Then nothing, or one experience in ten comes again, twice."""
    R = {}
    for kind in ('무리 4','임의'):
        r = np.random.default_rng(s+11); A,G = 512,8; X = rand(A,G,r) if kind == '임의' else rows(A,G,4,r)[0]; M = r.random(X.shape) < .4; w = list(zip(*np.where(~M))); u = list(zip(*np.where(M))); Y = np.where(M,-1,X); tx,tu = X[~M],X[M]; again = [w[i] for i in r.permutation(len(w))[:len(w)//10]]
        for p in (0,.1,.3,.5):
            m = life(Y,s,3,2); m.hurt(p,s); d = np.random.default_rng(s); top = {q:X[q] for q in w if d.random() >= p}
            for L in (f'{kind}: {int(p*100)}%가 죽음',f'{kind}: {int(p*100)}%가 죽고, 열에 하나를 다시 겪음'):
                if '다시' in L: m.live(mix([(int(a),int(g),int(X[a,g])) for a,g in again]*2,s+2),2); m.live([],3); top.update({q:X[q] for q in again})
                got = np.array([top.get(q,-1) for q in w]); miss = got < 0; both = got.copy(); both[miss] = kin(top,[q for q,z in zip(w,miss) if z]) if miss.any() else []
                R[L+', 겪은 것','회로'] = P100(ask(m,w) == tx); R[L+', 겪은 것','표'] = P100(got == tx); R[L+', 겪은 것','표 + 이웃에게 묻기'] = P100(both == tx)
                if '다시' not in L: R[L+', 겪은 것','표 세 벌'] = 100*(1-p**3)
                if kind != '임의': R[L+', 새 조합','회로'] = P100(ask(m,u) == tu); R[L+', 새 조합','표 + 이웃에게 묻기'] = P100(kin(top,u) == tu)
    return R
def t5(s):
    """Pattern completion. P patterns of sixteen features. Each was seen as four different cues, each with three quarters of it. Then a new cue shows eight features, some of them wrong."""
    R = {}
    for P in (4,16,64):
        for bad in (0,.25):
            r = np.random.default_rng(s*3+P); G,V = 16,16; F = r.integers(0,V,(P,G)); A = 4*P; X = np.repeat(F,4,0); Y = np.where(r.random(X.shape) < .25,-1,X); n = min(64,2*P); g_ = r.integers(0,P,n); Q = F[g_].copy(); sh = np.array([r.permutation(G)[:8] for _ in range(n)]); Z = np.full((n,G),-1)
            for i in range(n):
                for g in sh[i]: Z[i,g] = Q[i,g] if r.random() >= bad else (Q[i,g]+r.integers(1,V))%V
            c = [(A+i,g) for i in range(n) for g in range(G) if g not in sh[i]]; t = np.array([Q[a-A,g] for a,g in c]); m = Mem(A+n,G,s); m.live(mix([(int(a),int(g),int(Y[a,g])) for a,g in zip(*np.where(Y >= 0))]*2,s),8); m.live([],3); m.live(mix([(A+int(i),int(g),int(Z[i,g])) for i,g in zip(*np.where(Z >= 0))]*2,s+1),2); m.live([],2); L = f'무늬 {P}개, 단서의 {int(bad*100)}%가 틀림'; R[L,'회로'] = P100(ask(m,c) == t)
            H = np.zeros((P,G,V),np.float32); H[np.arange(P)[:,None],np.arange(G),F] = 1; H = H-1/V; W = np.einsum('pgv,phu->gvhu',H,H); W[np.arange(G),:,np.arange(G)] = 0; S = np.zeros((n,G,V),np.float32); i,g = np.where(Z >= 0); S[i,g,Z[i,g]] = 1; S[i,g] -= 1/V
            for _ in range(20): h = np.einsum('gvhu,nhu->ngv',W,S); S = np.eye(V,dtype=np.float32)[h.argmax(2)]-1/V
            R[L,'홉필드 망 (1982)'] = P100([S[a-A,g].argmax() == x for (a,g),x in zip(c,t)]); full = np.vstack([Y,Z]); E = hot(Y,[V]*G)[0]; q = hot(Z,[V]*G)[0]; k = np.exp(4*(q@E.T)); k /= k.sum(1,keepdims=True); B = (k@E).reshape(n,G,V); R[L,'현대 홉필드 (2021)'] = P100([B[a-A,g].argmax() == x for (a,g),x in zip(c,t)])
            for f in ('k-근접 이웃','무한 혼합(CRP)','ART'): R[L,f] = P100(fit(f,full,[V]*G,c,s) == t)
    return R
def t6(s):
    """Blanks in real tables: a fifth of the cells hidden."""
    R = {}
    for n,N in SETS.items():
        X,V = table(n,s); r = np.random.default_rng(s); M = r.random(X.shape) < .2; Y = np.where(M,-1,X); c = list(zip(*np.where(M))); t = X[M]; w = list(zip(*np.where(~M)))
        for k in (1,3): m = life(Y,s,k); R[N,f'회로, {k}번 겪음'] = P100(ask(m,c) == t); R[N+', 겪은 칸',f'회로, {k}번 겪음'] = P100(ask(m,w) == X[~M])
        for f in GRID: R[N,f] = P100(fit(f,Y,V,c,s) == t)
    return R
def mnist(s, n, side=14):
    d = np.load(HERE/'data'/'mnist14.npz'); q = np.random.default_rng(s).permutation(len(d['y']))[:n]; return d['X'][q].astype(int),d['y'][q].astype(int)
def t7(s):
    """The label is one more context, never lived for the test rows."""
    from sklearn.ensemble import RandomForestClassifier as RF; from sklearn.linear_model import LogisticRegression as LR; from sklearn.naive_bayes import BernoulliNB as NB
    R = {}
    for n,N in {**SETS,'mnist':'MNIST (14×14, 배움 700)'}.items():
        if n == 'mnist': X,y = mnist(s,1000); X = np.column_stack([X[:,X.max(0)>X.min(0)],y]); V = [2]*(X.shape[1]-1)+[10]
        else: X,V = table(n,s)
        A,G = X.shape; k = int(.7*A); y = X[:,-1]; tr = X[:k]; te = X[k:].copy(); te[:,-1] = -1; m = Mem(A,G,s); m.live(mix([(a,g,int(tr[a,g])) for a in range(k) for g in range(G)],s),8); m.live([],2); m.live(mix([(k+a,g,int(te[a,g])) for a in range(A-k) for g in range(G-1)],s+1),4); m.live([],2); c = [(a,G-1) for a in range(k,A)]; t = y[k:]; full = np.vstack([tr,te]); R[N,'회로'] = P100(ask(m,c) == t)
        for f in ('최빈값','k-근접 이웃','ART')+(('무한 혼합(CRP)',) if n != 'mnist' else ()):
            K = GRID[f][1]; q = np.random.default_rng(s).permutation(k)[:max(20,k//5)]; Y = full.copy(); Y[q,-1] = -1; K = max(K,key=lambda z: (GRID[f][0](Y,V,[(a,G-1) for a in q],seed=s,**z) == y[q]).mean()) if len(K) > 1 else K[0]; R[N,f] = P100(GRID[f][0](full,V,c,seed=s,**K) == t)
        H = hot(X[:,:-1],V[:-1])[0]; R[N,'단순 베이즈'] = P100(NB(alpha=.5).fit(H[:k],y[:k]).predict(H[k:]) == t); R[N,'로지스틱 회귀'] = P100(LR(max_iter=500).fit(H[:k],y[:k]).predict(H[k:]) == t); R[N,'랜덤 포레스트'] = P100(RF(200,random_state=s).fit(H[:k],y[:k]).predict(H[k:]) == t); R[N,'신경망 (은닉 128)'] = P100(MLP(H.shape[1],V[-1],seed=s).fit(H[:k],y[:k]).say(H[k:]) == t)
    return R
def t8(s):
    """One thing after another. (a) lists learned in turn, the same cues, new partners each time (AB-AC). (b) digits, two kinds at a time."""
    R = {}; r = np.random.default_rng(s); A,G,V = 40,8,40; X = np.stack([r.permutation(V) for _ in range(G)],1); m = Mem(A,G,s); inp = lambda a,g: np.concatenate([np.eye(A)[a],3*np.eye(G)[g]],1); nets = {n:MLP(A+G,V,seed=s) for n in ('신경망, 그냥','신경망, EWC','신경망, 되새김 20%')}; first = {}; mem = ([],[],[])
    for g in range(G):
        m.live(mix([(a,g,int(X[a,g])) for a in range(A)]*3,s+g),2); a = np.arange(A); Z,y = inp(a,np.full(A,g)),X[:,g]; nets['신경망, 그냥'].fit(Z,y,200,8); nets['신경망, EWC'].fit(Z,y,200,8,lam=100); nets['신경망, EWC'].keep(Z,y); q = r.permutation(A)[:A//5]
        nets['신경망, 되새김 20%'].fit(np.vstack([Z]+mem[0]*3),np.concatenate([y]+mem[1]*3),200,8); mem[0].append(Z[q]); mem[1].append(y[q])
        if g == 1: first = {**{n:P100(z.say(inp(a,0*a)) == X[:,0]) for n,z in nets.items()},'회로':P100(ask(m,[(b,0) for b in a]) == X[:,0])}
    m.live([],2); al = [(a,g) for a in range(A) for g in range(G)]; aa,gg = np.array(al).T
    for n,v in first.items(): R['목록 둘을 차례로 (AB-AC), 첫 목록',n] = v
    R['목록 여덟을 차례로, 모두','회로'] = P100(ask(m,al) == X[aa,gg]); [R.__setitem__(('목록 여덟을 차례로, 모두',n),P100(z.say(inp(aa,gg)) == X[aa,gg])) for n,z in nets.items()]; R['목록 둘을 차례로 (AB-AC), 첫 목록','표'] = R['목록 여덟을 차례로, 모두','표'] = 100.
    X,V = table('optdigits',s,1000); G = X.shape[1]; y = X[:,-1]; k = 700; H = hot(X[:,:-1],V[:-1])[0]; m = Mem(1000,G,s); nets = {n:MLP(H.shape[1],10,seed=s) for n in ('신경망, 그냥','신경망, EWC','신경망, 되새김 20%')}; mem = ([],[]); O = np.random.default_rng(s).permutation(10)
    for i in range(5):
        q = np.where(np.isin(y[:k],O[2*i:2*i+2]))[0]; m.live(mix([(int(a),g,int(X[a,g])) for a in q for g in range(G)],s+i),4); nets['신경망, 그냥'].fit(H[q],y[q]); nets['신경망, EWC'].fit(H[q],y[q],lam=100); nets['신경망, EWC'].keep(H[q],y[q]); nets['신경망, 되새김 20%'].fit(np.vstack([H[q]]+mem[0]*2),np.concatenate([y[q]]+mem[1]*2)); z = q[:len(q)//5]; mem[0].append(H[z]); mem[1].append(y[z])
    m.live([],2); m.live(mix([(a,g,int(X[a,g])) for a in range(k,1000) for g in range(G-1)],s),4); m.live([],2); L = '손글씨 숫자를 두 가지씩 차례로'; t = y[k:]; R[L,'회로'] = P100(ask(m,[(a,G-1) for a in range(k,1000)]) == t); [R.__setitem__((L,n),P100(z.say(H[k:]) == t)) for n,z in nets.items()]; m = Mem(1000,G,s); m.live(mix([(a,g,int(X[a,g])) for a in range(k) for g in range(G)],s),8); m.live([],2); m.live(mix([(a,g,int(X[a,g])) for a in range(k,1000) for g in range(G-1)],s),4); m.live([],2)
    M = '같은 숫자를 섞어서'; R[M,'회로'] = P100(ask(m,[(a,G-1) for a in range(k,1000)]) == t); R[M,'신경망, 그냥'] = P100(MLP(H.shape[1],10,seed=s).fit(H[:k],y[:k]).say(H[k:]) == t); full = X.copy(); full[k:,-1] = -1; R[L,'k-근접 이웃 (모두 저장)'] = R[M,'k-근접 이웃 (모두 저장)'] = P100(knn(full,V,[(a,G-1) for a in range(k,1000)],5) == t); return R
def t9(s):
    """The meaning of a quarter of the contexts changes for everybody. One cue in five lives it again. What do the others say?"""
    R = {}
    for n in ('무리 4','무리 16','mushroom','soybean','zoo'):
        r = np.random.default_rng(s+5)
        if n[0] == '무': X = rows(600,16,int(n[2:]),r,16)[0]; V = [16]*16; N = n
        else: X,V = table(n,s); N = SETS[n]
        A,G = X.shape; M = r.random(X.shape) < .2; ch = [g for g in r.permutation(G) if V[g] > 1][:max(1,G//4)]; Z = X.copy(); 
        for g in ch: Z[:,g] = (X[:,g]+r.integers(1,V[g]))%V[g]
        new = r.permutation(A)[:A//5]; e1 = mix([(int(a),int(g),int(X[a,g])) for a,g in zip(*np.where(~M))]*2,s); e2 = mix([(int(a),int(g),int(Z[a,g])) for a in new for g in ch if not M[a,g]]*2,s+1); m = Mem(A,G,s); m.live(e1,8); m.live([],2); m.live(e2,2); m.live([],4); T = Tab().live(e1).live(e2); oth = [a for a in range(A) if a not in set(new)]; c = [(a,g) for a in oth for g in ch if not M[a,g]]; t = np.array([Z[p] for p in c]); keep = [(a,g) for a in range(A) for g in range(G) if g not in set(ch) and not M[a,g]]; u = [(a,g) for a in oth for g in ch if M[a,g]]
        lab = N+': 소식을 못 들은 단서, 바뀐 맥락'; R[lab,'회로'] = P100(ask(m,c) == t); R[lab,'표, 마지막 것'] = P100([T.last(*p) == x for p,x in zip(c,t)]); R[N+': 안 바뀐 맥락, 겪은 칸','회로'] = P100(ask(m,keep) == np.array([X[p] for p in keep])); R[N+': 소식을 못 들은 단서, 겪은 적도 없던 칸','회로'] = P100(ask(m,u) == np.array([Z[p] for p in u]))
        Y = np.where(M,-1,X); Y[np.ix_(oth,ch)] = -1; [Y.__setitem__((a,g),Z[a,g] if not M[a,g] else -1) for a in new for g in ch]
        for f in ('k-근접 이웃','무한 혼합(CRP)'): R[lab,'바뀐 것을 알려 준 '+f] = P100(fit(f,Y,V,c,s) == t); R[N+': 소식을 못 들은 단서, 겪은 적도 없던 칸','바뀐 것을 알려 준 '+f] = P100(fit(f,Y,V,u,s) == np.array([Z[p] for p in u]))
        Y = np.where(M,-1,X); [Y.__setitem__((a,g),Z[a,g]) for a in new for g in ch if not M[a,g]]; R[N+': 소식을 못 들은 단서, 겪은 적도 없던 칸','k-근접 이웃, 모르는 채로'] = P100(fit('k-근접 이웃',Y,V,u,s) == np.array([Z[p] for p in u]))
    return R
TESTS = {'1':t1,'2':t2,'3':t3,'4':t4,'5':t5,'6':t6,'7':t7,'8':t8,'9':t9}
