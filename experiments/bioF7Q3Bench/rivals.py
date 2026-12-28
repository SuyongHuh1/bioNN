"""Rivals. Each sees every experience cleanly and all at once, and where it has a knob, picks it on a tenth of its own training cells. The circuit gets no such choice.
X holds small integers, -1 where nothing is known."""
import numpy as np, zlib, lzma, warnings; from collections import Counter, defaultdict
warnings.filterwarnings('ignore')
def hot(X, V):      # one-hot, zeros where unknown
    A,G = X.shape; o = np.concatenate([[0],np.cumsum(V)]); H = np.zeros((A,o[-1]),np.float32); a,g = np.where(X >= 0); H[a,o[g]+X[a,g]] = 1; return H,o
def mode(X, V, cells, **k): m = [np.bincount(X[X[:,g]>=0,g],minlength=V[g]).argmax() for g in range(X.shape[1])]; return np.array([m[g] for a,g in cells])
def knn(X, V, cells, k=5, **_):
    H,o = hot(X,V); K = (X >= 0).astype(np.float32); S = (H@H.T+1)/(K@K.T+2); np.fill_diagonal(S,-1); out = []; near = {}
    for a,g in cells:
        if a not in near: near[a] = np.argsort(-S[a],kind='stable')
        n = near[a]; n = n[X[n,g] >= 0][:k]; out.append(np.bincount(X[n,g],weights=S[a,n],minlength=V[g]).argmax() if len(n) else -1)
    return np.array(out)
def svd(X, V, cells, k=5, rounds=40, **_):
    H,o = hot(X,V); known = np.concatenate([np.repeat((X[:,g]>=0)[:,None],V[g],1) for g in range(X.shape[1])],1); mu = (H*known).sum(0)/np.maximum(known.sum(0),1); Z = np.where(known,H,mu)
    for _ in range(rounds): U,S,W = np.linalg.svd(Z-mu,full_matrices=False); L = (U[:,:k]*np.maximum(S[:k]-1,0))@W[:k]+mu; Z = np.where(known,H,L)
    return np.array([L[a,o[g]:o[g+1]].argmax() for a,g in cells])
def forest(X, V, cells, trees=100, seed=0, **_):
    from sklearn.ensemble import RandomForestClassifier as RF; H,o = hot(X,V); out = np.zeros(len(cells),int); c = np.array(cells)
    for g in np.unique(c[:,1]):
        q = np.where(c[:,1]==g)[0]; use = np.r_[0:o[g],o[g+1]:o[-1]]; t = X[:,g] >= 0; out[q] = RF(trees,n_jobs=1,random_state=seed).fit(H[t][:,use],X[t,g]).predict(H[c[q,0]][:,use])
    return out
def crp(X, V, cells, alpha=1., beta=.5, sweeps=40, burn=20, seed=0, **_):
    """Infinite mixture of categorical columns by collapsed Gibbs: the ideal observer when cues fall into hidden groups (Anderson 1991; one-sided Kemp 2006). It sees everything at once and goes over it forty times."""
    r = np.random.default_rng(seed); A,G = X.shape; H,o = hot(X,V); b = np.full(o[-1],beta,np.float64); Vg = np.array(V)*beta; own = [np.where(H[a])[0] for a in range(A)]; gs = [np.where(X[a]>=0)[0] for a in range(A)]
    z = np.full(A,-1); C = np.zeros((A+2,o[-1])); N = np.zeros((A+2,G)); n = np.zeros(A+2,int); P = np.zeros((A,o[-1])); live = 1
    for s in range(sweeps):
        for a in r.permutation(A):
            if z[a] >= 0: C[z[a],own[a]] -= 1; N[z[a],gs[a]] -= 1; n[z[a]] -= 1
            u = np.where(n[:live] > 0)[0]; e = np.where(n[:live+1] == 0)[0][0]; k = np.append(u,e); l = np.log(np.where(k==e,alpha,n[k]))+(np.log(C[np.ix_(k,own[a])]+beta)-np.log(N[np.ix_(k,gs[a])]+Vg[gs[a]])).sum(1)
            p = np.exp(l-l.max()); j = k[min(np.searchsorted(np.cumsum(p),r.random()*p.sum()),len(k)-1)]; z[a] = j; C[j,own[a]] += 1; N[j,gs[a]] += 1; n[j] += 1; live = max(live,j+1)
        if s >= burn: P += (C[z]+beta)/np.repeat(N[z]+Vg,V,axis=1)
    crp.groups = int((n>0).sum()); return np.array([P[a,o[g]:o[g+1]].argmax() for a,g in cells])
def art(X, V, cells, rho=.6, rate=.3, passes=3, seed=0, **_):
    """Fuzzy ART over one-hot lines, unknown lines left out of choice and match. A whole cue comes at once."""
    r = np.random.default_rng(seed); H,o = hot(X,V); A,G = X.shape; Vr = np.repeat(np.arange(G),V); W = np.zeros((0,o[-1]),np.float32); own = [H[a] for a in range(A)]; K = X >= 0
    def best(a):
        kn = K[a][Vr]; m = np.minimum(W[:,kn],own[a][kn]).sum(1); return np.argsort(-(m/(.001+W[:,kn].sum(1))),kind='stable'),m/max(1,K[a].sum())
    for p in range(passes):
        for a in r.permutation(A):
            kn = K[a][Vr]
            if len(W):
                i,m = best(a); i = i[m[i] >= rho]
                if len(i): j = i[0]; W[j,kn] = (1-rate)*W[j,kn]+rate*(np.minimum(W[j,kn],own[a][kn]) if rate >= 1 else own[a][kn]); continue
            w = np.zeros(o[-1],np.float32); w[kn] = own[a][kn]; W = np.vstack([W,w])
    out = []; cat = {}; art.groups = len(W)
    for a,g in cells:
        if a not in cat: cat[a] = best(a)[0]
        w = next((W[j,o[g]:o[g+1]] for j in cat[a] if W[j,o[g]:o[g+1]].max() > 0),None); out.append(w.argmax() if w is not None else -1)
    return np.array(out)
GRID = {'최빈값':(mode,[{}]),'k-근접 이웃':(knn,[dict(k=k) for k in (1,3,5,10,20)]),'행렬 분해':(svd,[dict(k=k) for k in (1,2,4,8,16)]),'ART':(art,[dict(rho=p,rate=q) for p in (.3,.5,.6,.7,.8,.9) for q in (.1,.3,1)]),'무한 혼합(CRP)':(crp,[dict(beta=b) for b in (.01,.03,.1,.5)]),'랜덤 포레스트':(forest,[{}])}
def fit(name, X, V, cells, seed=0):
    f,K = GRID[name]
    if len(K) > 1:
        r = np.random.default_rng(seed+99); a,g = np.where(X >= 0); q = r.permutation(len(a))[:max(50,min(1500,len(a)//10))]; Y = X.copy(); Y[a[q],g[q]] = -1; c = list(zip(a[q],g[q])); t = X[a[q],g[q]]; K = [max(K,key=lambda k: (f(Y,V,c,seed=seed,**({**k,'sweeps':20,'burn':10} if name.startswith('무한') else k)) == t).mean())]
    return f(X,V,cells,seed=seed,**K[0])
class MLP:
    """One hidden layer, softmax, Adam. ewc: penalty on what earlier tasks leaned on."""
    def __init__(s, i, o, h=128, lr=.003, seed=0): r = np.random.default_rng(seed); s.p = [r.normal(0,(2/i)**.5,(i,h)),np.zeros(h),r.normal(0,(1/h)**.5,(h,o)),np.zeros(o)]; s.lr = lr; s.r = r; s.reset(); s.F = []; 
    def reset(s): s.m = [0*x for x in s.p]; s.v = [0*x for x in s.p]; s.t = 0
    def out(s, X): return np.maximum(X@s.p[0]+s.p[1],0)@s.p[2]+s.p[3]
    def grad(s, X, y): h = np.maximum(X@s.p[0]+s.p[1],0); q = h@s.p[2]+s.p[3]; q = np.exp(q-q.max(1,keepdims=True)); q /= q.sum(1,keepdims=True); d = q; d[np.arange(len(y)),y] -= 1; d /= len(y); e = (d@s.p[2].T)*(h>0); return [X.T@e,e.sum(0),h.T@d,d.sum(0)]
    def fit(s, X, y, epochs=30, bs=32, lam=0):
        s.reset()
        for _ in range(epochs):
            for q in np.array_split(s.r.permutation(len(y)),max(1,len(y)//bs)):
                g = s.grad(X[q],y[q]); g = [a+sum(lam*F[i]*(s.p[i]-P[i]) for F,P in s.F) for i,a in enumerate(g)] if lam else g; s.t += 1
                for i,a in enumerate(g): s.m[i] = .9*s.m[i]+.1*a; s.v[i] = .999*s.v[i]+.001*a*a; s.p[i] = s.p[i]-s.lr*(s.m[i]/(1-.9**s.t))/(np.sqrt(s.v[i]/(1-.999**s.t))+1e-8)
        return s
    def keep(s, X, y): F = [0*x for x in s.p]; [F.__setitem__(i,F[i]+a*a/len(y)) for q in range(len(y)) for i,a in enumerate(s.grad(X[q:q+1],y[q:q+1]))]; s.F.append((F,[x.copy() for x in s.p]))
    def say(s, X): return s.out(X).argmax(1)
