"""lm.py가 남긴 것을 읽어 견준다. 모든 쪽이 같은 꼴의 더하기 읽개를 쓴다: c·(언어 모델의 로그 점수) + 색마다의 치우침 + w·기억.
python3 judge_lm.py 결과.pkl"""
import sys, pickle, numpy as np
from scipy.optimize import minimize
P = pickle.load(open(sys.argv[1],'rb')); D,a = P['D'],P['cut']; V = 4; A,B = D[:a],D[a:]; C = [d for d in A if 'near' in d]
def fit(X, y, l2=1e-2):
    sd = X.reshape(-1,X.shape[2]).std(0)+1e-9; X = X/sd; Y = np.eye(V)[y]
    def f(w): o = X@w; o -= o.max(1,keepdims=True); p = np.exp(o); p /= p.sum(1,keepdims=True); return -np.log(p[np.arange(len(y)),y]+1e-12).mean()+l2*(w@w)/2,np.einsum('nv,nvd->d',p-Y,X)/len(y)+l2*w
    return minimize(f,np.ones(X.shape[2])*.1,jac=True,method='L-BFGS-B').x/sd
def feat(d, text, mem=None): L = d[text][0]; X = [L[:,:,None],np.broadcast_to(np.eye(V),(len(L),V,V))]; return np.concatenate(X+([d['M'][mem]] if mem else []),2)
def cat(D, *k): return np.concatenate([feat(d,*k) for d in D])
y = lambda D: np.concatenate([d['y'] for d in D]); T = y(B); kind = np.concatenate([d['c'] for d in B]).astype(str); W = np.repeat(np.arange(len(B)),[len(d['y']) for d in B]); ok = {}; loss = {}
def put(n, o): o = o-np.logaddexp.reduce(o,axis=1,keepdims=True); ok[n] = (o.argmax(1) == T).astype(float); loss[n] = -o[np.arange(len(T)),T]
put('언어 모델만',cat(B,'none')@fit(cat(A,'none'),y(A)))
for m in ('그 칸만','검색 스물','Q3 답 하나','Q3 증거'): put('더함: '+m,cat(B,'none',m)@fit(cat(A,'none',m),y(A)))
tok = {n:np.concatenate([d['none'][1] for d in B]).mean() for n in ok}
if C:
    for t,n in (('own','글로: 그 칸'),('near','글로: 검색 스물')): put(n,cat(B,t)@fit(cat(C,t),y(C))); put(n+' (눈금 없이)',np.concatenate([d[t][0] for d in B])); tok[n] = tok[n+' (눈금 없이)'] = np.concatenate([d[t][1] for d in B]).mean()
K = ['전체']+sorted(set(kind)); mask = lambda k: np.ones(len(T),bool) if k == '전체' else kind == k
print(P['name'],P['model'],'배움',len(A),'시험',len(B),'물음',len(T),{k:int(mask(k).sum()) for k in K})
for n in ok: print(f"{n:<22}",' | '.join(f"{k} {100*ok[n][mask(k)].mean():.1f}" for k in K),f"| 손실 {loss[n].mean():.3f} | 토큰 {tok[n]:.0f}")
r = np.random.default_rng(0); I = [np.flatnonzero(W == w) for w in range(len(B))]; bs = [np.concatenate([I[j] for j in r.integers(len(B),size=len(B))]) for _ in range(2000)]
def diff(p, q, k):
    if p not in ok or q not in ok: return
    d = 100*(ok[p]-ok[q]); z = mask(k); g = [d[b][z[b]].mean() for b in bs if z[b].any()]; print(f"{p} − {q} ({k}) = {d[z].mean():+.1f} [{np.percentile(g,2.5):+.1f}, {np.percentile(g,97.5):+.1f}]")
diff('더함: Q3 증거','글로: 검색 스물 (눈금 없이)','전체'); diff('더함: Q3 증거','언어 모델만','안 겪음'); diff('더함: 그 칸만','언어 모델만','안 겪음'); diff('더함: Q3 증거','더함: Q3 답 하나','전체'); diff('더함: Q3 증거','더함: 검색 스물','전체'); diff('더함: 그 칸만','언어 모델만','소식, 못 들음'); diff('더함: Q3 증거','언어 모델만','소식, 못 들음'); diff('더함: Q3 증거','글로: 검색 스물','전체'); diff('더함: 검색 스물','글로: 검색 스물','전체')
