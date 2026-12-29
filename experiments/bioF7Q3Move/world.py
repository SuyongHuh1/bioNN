"""The same AI, the same life, different memories. A world: objects of hidden kinds, contexts, four possible answers. The AI sees a noisy picture of the answer and is right about three times in four. What the memory hands over is the only thing that differs."""
from tell import *; from mem import Mem; import math; from collections import Counter, defaultdict
V = 4; KIND = ('겪음','안 겪음','예외','소식, 들음','소식, 못 들음')
def world(s, A=96, G=16, K=12, lived=.5, noise=.1, exc=.05, news=2, heard=.25, times=(1,2,3)):
    r = np.random.default_rng(s*101+7); kind = r.integers(0,K,A); rule = r.integers(0,V,(K,G)); X = rule[kind].copy(); E = r.random((A,G)) < exc; X[E] = (X[E]+r.integers(1,V,E.sum()))%V; Z = X.copy(); ch = r.permutation(G)[:news]; new = (rule+r.integers(1,V,(K,G)))%V
    for g in ch: Z[~E[:,g],g] = new[kind[~E[:,g]],g]
    say = lambda v: int(v) if r.random() >= noise else int((v+r.integers(1,V))%V); L = r.random((A,G)) < lived
    def mixed(e): return [e[i] for i in r.permutation(len(e))]
    e1 = mixed([(a,g,say(X[a,g])) for a in range(A) for g in range(G) if L[a,g] for _ in range(r.choice(times))]); H = np.zeros((A,G),bool); H[:,ch] = r.random((A,news)) < heard; e2 = mixed([(a,int(g),say(Z[a,g])) for a in range(A) for g in ch if H[a,g] for _ in range(2)])
    k = np.full((A,G),'안 겪음',object); k[L] = '겪음'; k[E] = '예외'; k[~L&E] = ''      # nobody could know those
    for g in ch: k[:,g] = np.where(E[:,g],'',np.where(H[:,g],'소식, 들음','소식, 못 들음'))
    Q = []
    for n in KIND: z = np.argwhere(k == n); Q += [(int(a),int(g),n) for a,g in z[r.permutation(len(z))[:16]]]
    return dict(A=A,G=G,K=K,kind=kind,Z=Z,e1=e1,e2=e2,Q=Q,y=np.array([Z[a,g] for a,g,_ in Q]),c=np.array([n for *_,n in Q]),ch=ch,s=s)
def real(s, name, A=96, G=16, lived=.5, noise=0, news=2, heard=.25, times=(1,2,3)):
    """The same life, but the objects are the rows of a real table and the contexts its columns; values rarer than the three commonest count as one. Nobody can know kinds here."""
    from worlds import table as tab; r = np.random.default_rng(s*101+7); X,_ = tab(name,s); g = [i for i in r.permutation(X.shape[1]) if len(np.unique(X[:,i])) > 1][:G]; X = X[r.permutation(len(X))[:A]][:,g]; A,G = X.shape
    Y = np.zeros_like(X); [Y.__setitem__((slice(None),j),np.array([{v:min(k,V-1) for k,(v,_) in enumerate(Counter(X[:,j].tolist()).most_common())}[v] for v in X[:,j].tolist()])) for j in range(G)]; X = Y; Z = X.copy(); ch = r.permutation(G)[:news]
    for j in ch: Z[:,j] = (X[:,j]+r.integers(1,V))%V
    L = r.random((A,G)) < lived; mixed = lambda e: [e[i] for i in r.permutation(len(e))]; e1 = mixed([(a,j,int(X[a,j])) for a in range(A) for j in range(G) if L[a,j] for _ in range(r.choice(times))]); H = np.zeros((A,G),bool); H[:,ch] = r.random((A,news)) < heard; e2 = mixed([(a,int(j),int(Z[a,j])) for a in range(A) for j in ch if H[a,j] for _ in range(2)])
    k = np.full((A,G),'안 겪음',object); k[L] = '겪음'
    for j in ch: k[:,j] = np.where(H[:,j],'소식, 들음','소식, 못 들음')
    Q = []
    for n in KIND: z = np.argwhere(k == n); Q += [(int(a),int(j),n) for a,j in z[r.permutation(len(z))[:16]]]
    return dict(A=A,G=G,K=1,kind=np.zeros(A,int),Z=Z,e1=e1,e2=e2,Q=Q,y=np.array([Z[a,j] for a,j,_ in Q]),c=np.array([n for *_,n in Q]),ch=ch,s=s)
def senses(W):      # what the AI sees: a picture of the answer, in noise, and now and then the picture of another answer
    r = np.random.default_rng(abs(W['s'])+9); P = np.random.default_rng(0).normal(size=(V,16)); y = W['y']; bad = r.random(len(y)) < .22; look = np.where(bad,(y+r.integers(1,V,len(y)))%V,y); return P[look]+r.normal(size=(len(y),16))*1.1
def live(W, odds=.02, fair=0, aim=0, echo=0, dim=.1, later=0, age=0, stale=0, wow=0, calm_=.4, gain=0, rest=2, end=4, **k):
    put5(odds,3 if odds else 0,fair,aim,echo,dim,later,age,stale,wow,calm_,gain); m = Mem(W['A'],W['G'],W['s'],**k); m.live(W['e1'],8); m.live([],rest); m.live(W['e2'],2); m.live([],end); return m
# ---- messages: for every query a table, 4 answers x channels
def none(W): return np.zeros((len(W['Q']),V,1))
def exact(W):      # key-value: what I lived here, how often, and the last one
    h = defaultdict(list); [h[a,g].append(v) for a,g,v in W['e1']+W['e2']]; M = np.zeros((len(W['Q']),V,3))
    for i,(a,g,_) in enumerate(W['Q']):
        for v in h[a,g]: M[i,v,0] += 1
        if h[a,g]: M[i,h[a,g][-1],1] = 1; M[i,:,2] = 1
    return M
def near(W, top=5):      # besides, the lived experiences of the most alike others in this context: how alike, how many, how recent
    A,G = W['A'],W['G']; h = defaultdict(list); [h[a,g].append((t,v)) for t,(a,g,v) in enumerate(W['e1']+W['e2'])]; B = np.full((A,G),-1); [B.__setitem__(k,x[-1][1]) for k,x in h.items()]
    M = np.zeros((len(W['Q']),V,7)); M[:,:,:3] = exact(W)
    for i,(a,g,_) in enumerate(W['Q']):
        both = (B[a] >= 0)&(B >= 0); both[:,g] = False; n = both.sum(1); z = (((B == B[a])&both).sum(1)-n/V)/np.sqrt(n+3); z[a] = -9
        for b in [b for b in np.argsort(-z) if h.get((b,g)) and b != a][:top]: t,v = h[b,g][-1]; w = max(0,z[b]); M[i,v,3] += w; M[i,v,4] += 1; M[i,v,5] = max(M[i,v,5],w); M[i,v,6] += w*(t >= len(W['e1']))
    return M
def sorted_(W):      # everything is kept, and an ideal sorter (infinite mixture, forty sweeps over all of it) says who is alike; then all of them speak, with their dates
    from rivals import crp; A,G = W['A'],W['G']; E = W['e1']+W['e2']; h = defaultdict(list); [h[a,g].append((t,v)) for t,(a,g,v) in enumerate(E)]; Y = np.full((A,G),-1)
    for (a,g),x in h.items():
        Y[a,g] = Counter(v for t,v in x).most_common(1)[0][0]
    P = together(Y,W['s']); M = np.zeros((len(W['Q']),V,7)); M[:,:,:3] = exact(W)
    for i,(a,g,_) in enumerate(W['Q']):
        for b in range(A):
            if b != a and P[a,b] > .05:
                for t,v in h.get((b,g),()): M[i,v,3] += P[a,b]; M[i,v,4] += P[a,b]*(t >= len(W['e1'])); M[i,v,5] = max(M[i,v,5],P[a,b]); M[i,v,6] += 1
    return M
def together(Y, seed, alpha=1., beta=.1, sweeps=60, burn=30):      # how often two cues sit in one group
    r = np.random.default_rng(seed); A,G = Y.shape; z = np.full(A,-1); C = np.zeros((A+1,G,V)); n = np.zeros(A+1,int); P = np.zeros((A,A)); gs = [np.where(Y[a] >= 0)[0] for a in range(A)]
    for s in range(sweeps):
        for a in r.permutation(A):
            g = gs[a]; v = Y[a,g]
            if z[a] >= 0: C[z[a],g,v] -= 1; n[z[a]] -= 1
            u = np.where(n > 0)[0]; k = np.append(u,np.where(n == 0)[0][0]); c = C[k][:,g]; l = np.log(np.append(n[u],alpha))+(np.log(c[:,np.arange(len(g)),v]+beta)-np.log(c.sum(2)+V*beta)).sum(1); p = np.exp(l-l.max()); z[a] = k[min(np.searchsorted(p.cumsum(),r.random()*p.sum()),len(k)-1)]; C[z[a],g,v] += 1; n[z[a]] += 1
        if s >= burn: P += z[:,None] == z
    return P/(sweeps-burn)
def oracle(W):      # somebody who knows the kinds and which contexts changed: about the most that anybody could get out of this life
    M = np.zeros((len(W['Q']),V,1)); by = defaultdict(Counter); my = defaultdict(Counter); ch = set(W['ch'].tolist()); lik = lambda x,v: .9 if x == v else .1/3
    for j,E in enumerate((W['e1'],W['e2'])):
        for a,g,v in E:
            if (g in ch) == (j == 1): by[W['kind'][a],g][v] += 1; my[a,g][v] += 1
    for i,(a,g,_) in enumerate(W['Q']):
        R = np.array([sum(n*math.log(.95*lik(x,v)+.05*sum(lik(x,u) for u in range(V) if u != v)/3) for x,n in (by[W['kind'][a],g]-my[a,g]).items()) for v in range(V)]); R = np.exp(R-R.max()); R /= R.sum(); T = .95*R+.05*(1-R)/3
        M[i,:,0] = np.log(T)+[sum(n*math.log(lik(x,v)) for x,n in my[a,g].items()) for v in range(V)]
    return M-M.max(1,keepdims=True)
def answer(W, m):      # the memory's one answer
    M = np.zeros((len(W['Q']),V,2))
    for i,(a,g,_) in enumerate(W['Q']):
        v,l = m.ask(a,g)
        if v is not None: M[i,v] = 1,l
    return M
def ties(W, m, Vo):      # and how strongly the tied cells hold each candidate
    M = np.zeros((len(W['Q']),V,4)); M[:,:,:2] = answer(W,m)
    for i,o in enumerate(Vo):
        for who,v,w,tie,*_x in o: M[i,v,2 if who < 0 else 3] += w*tie
    return M
def whole(W, m, Vo):      # every voice with its grounds: how well the cue fits that cell beyond chance, how strongly it lights it, whether I left it a mark
    M = np.zeros((len(W['Q']),V,8)); M[:,:,:4] = ties(W,m,Vo)
    for i,o in enumerate(Vo):
        for who,v,w,tie,I,hit,miss,luck,n in o:
            if who >= 0: fit = max(0,(hit-luck)/math.sqrt(hit+miss+3)); M[i,v,4] += w*fit; M[i,v,5] = max(M[i,v,5],w*fit); M[i,v,6] += w*I/4; M[i,v,7] += (n%1 > .2)*w
    return M
def round_(W, m, Vo):      # and what the others of its cells say for themselves
    M = np.zeros((len(W['Q']),V,11)); M[:,:,:8] = whole(W,m,Vo)
    for i,(a,g,_) in enumerate(W['Q']):
        for who,v,w,tie,call in circle(m,a,g): M[i,v,8] += tie*w; M[i,v,9] += tie; M[i,v,10] = max(M[i,v,10],tie*w)
    return M
def timely(W, m, Vo):      # and how long ago each of them really lived it
    M = np.zeros((len(W['Q']),V,14)); M[:,:,:11] = round_(W,m,Vo)
    for i,(a,g,_) in enumerate(W['Q']):
        for who,v,w,tie,lit,*_x in Vo[i]: M[i,v,11] += (who < 0)*w*lit
        for who,v,w,tie,lit in circle(m,a,g): M[i,v,12] += tie*w*lit; M[i,v,13] = max(M[i,v,13],tie*w*lit)
    return M
def dated(W, m, Vo):      # the same table as before, but whoever let go is a witness like the others: the cell speaks the word, the mark says who stands behind it and since when
    M = np.zeros((len(W['Q']),V,14)); M[:,:,:8] = whole(W,m,Vo)
    for i,(a,g,_) in enumerate(W['Q']):
        for who,v,w,tie,lit,*_x in Vo[i]: M[i,v,11] += (who < 0)*w*lit
        for who,v,w,tie,lit in circle(m,a,g)+stood(m,a,g):
            if tie == 2: M[i,v,2] += HELD; M[i,v,11] += HELD*lit; continue
            if who == a: continue
            w = min(w,HELD) if (who,v) else w; M[i,v,8] += tie*w; M[i,v,9] += tie; M[i,v,10] = max(M[i,v,10],tie*w); M[i,v,12] += tie*w*lit; M[i,v,13] = max(M[i,v,13],tie*w*lit)
    return M
HELD = .7      # what a contact was worth when it was let go
class Net:
    """score of a candidate = f(the AI's own logit for it, what the memory says of it, the best of the others). One small net for every candidate, so the reader cannot learn a world."""
    def __init__(s, seed=0, hid=16): s.seed,s.hid = seed,hid
    def feat(s, L, M): X = np.concatenate([L[:,:,None],M],2); B = np.stack([np.delete(X,v,1).max(1) for v in range(V)],1); return np.concatenate([X,B],2)
    def fit(s, L, M, y, steps=1500, lr=.01, l2=1e-3):
        X = s.feat(L,M); s.mu,s.sd = X.mean((0,1)),X.std((0,1))+1e-6; X = (X-s.mu)/s.sd; r = np.random.default_rng(s.seed); d = X.shape[2]; P = [r.normal(size=(d,s.hid))*.5/math.sqrt(d),np.zeros(s.hid),np.zeros(s.hid),np.zeros(d)]; m = [0*p for p in P]; q = [0*p for p in P]; Y = np.eye(V)[y]
        for t in range(1,steps+1):
            b = r.integers(0,len(y),256); x = X[b]; h = np.tanh(x@P[0]+P[1]); o = h@P[2]+x@P[3]; p = np.exp(o-o.max(1,keepdims=True)); p /= p.sum(1,keepdims=True); e = (p-Y[b])/len(b); dh = e[:,:,None]*P[2]*(1-h*h); g = [np.einsum('nvd,nvh->dh',x,dh),dh.sum((0,1)),np.einsum('nv,nvh->h',e,h),np.einsum('nv,nvd->d',e,x)]
            for i in range(4): gi = g[i]+l2*P[i]*(i != 1); m[i] = .9*m[i]+.1*gi; q[i] = .999*q[i]+.001*gi*gi; P[i] = P[i]-lr*(1-t/steps*.9)*(m[i]/(1-.9**t))/(np.sqrt(q[i]/(1-.999**t))+1e-8)
        s.P = P; return s
    def prob(s, L, M): X = (s.feat(L,M)-s.mu)/s.sd; o = np.tanh(X@s.P[0]+s.P[1])@s.P[2]+X@s.P[3]; p = np.exp(o-o.max(1,keepdims=True)); return p/p.sum(1,keepdims=True)
def job(j):
    s,wk,sets = j; W = real(s,**wk) if 'name' in wk else world(s,**wk); R = dict(y=W['y'],c=W['c'],S=senses(W)); R.update({'기억 없음':none(W),'내 경험만 (열쇠-값)':exact(W),'닮은 경험 다섯':near(W),'닮은 경험 스물':near(W,20),'다 저장하고 이상적으로 정리':sorted_(W)}); R['Bidx'] = one.index_bits(W['A'],W['G'],len({(a,g) for a,g,_ in W['e1']+W['e2']}),W['G']*V)
    if 'name' not in wk: R['상한 (무리를 아는 신)'] = oracle(W)
    for n,k in sets.items(): m = live(W,**k); Vo = [voices(m,a,g) for a,g,_ in W['Q']]; R[n+' 답 하나'] = answer(W,m); R[n+' 세기'] = ties(W,m,Vo); R[n+' 근거까지'] = whole(W,m,Vo); R[n+' 둘레까지'] = round_(W,m,Vo); R[n+' 언제까지'] = timely(W,m,Vo); R[n+' 흔적의 때까지'] = dated(W,m,Vo); R['V'+n] = Vo; R['B'+n] = m.bits()
    h = defaultdict(set); [h[g].add(a) for a,g,_ in W['e1']+W['e2']]; R['N검색'] = np.mean([sum(len(h[g2]) for g2 in range(W['G']) if a in h[g2]) for a,g,_ in W['Q']])      # entries looked at for one question, with the best index: everybody who lived what I lived
    for n,k in sets.items():
        q = (C.c_int*64)(); f = (C.c_float*64)(); T = [[q[i] for i in range(L5.ties(m.m.m,a,q,f))] for a in range(W['A'])]; s_ = Counter(c for t in T for c in t); R['N'+n] = np.mean([sum(s_[c]+W['G'] for c in T[a]) for a,g,_ in W['Q']])      # (of the last circuit)
    R['W'] = W; return R
def table(R, cut, reps=3, names=None):
    from sklearn.neural_network import MLPClassifier; S = np.concatenate([x['S'] for x in R]); y = np.concatenate([x['y'] for x in R]); c = np.concatenate([x['c'] for x in R]); w = np.concatenate([[i]*len(x['y']) for i,x in enumerate(R)]); tr = w < cut
    ya = np.random.default_rng(5).integers(0,V,6000); ai = MLPClassifier((48,),max_iter=60,random_state=0).fit(senses(dict(s=10**7,y=ya)),ya); L = np.log(ai.predict_proba(S)+1e-6); T = {}
    for n in names or [k for k in R[0] if isinstance(R[0][k],np.ndarray) and R[0][k].ndim == 3]:
        M = np.concatenate([x[n] for x in R]); p = np.mean([Net(q).fit(L[tr],M[tr],y[tr]).prob(L[~tr],M[~tr]) for q in range(reps)],0); ok = p.argmax(1) == y[~tr]; T[n] = dict(ok=ok,nll=-np.log(p[np.arange(len(p)),y[~tr]]+1e-9),w=w[~tr],c=c[~tr])
        print(f"{n:22s} {100*ok.mean():5.1f}  손실 {T[n]['nll'].mean():.3f} | "+' | '.join(f"{k} {100*ok[c[~tr]==k].mean():.0f}" for k in KIND if (c[~tr]==k).any()),flush=True)
    return T
