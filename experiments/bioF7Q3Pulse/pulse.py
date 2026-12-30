"""같은 AI에 표를 주거나 펄스를 준다. python3 pulse.py 첫시드 배움 시험"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent)); from speak import *; import pickle
from sklearn.neural_network import MLPClassifier; from scipy.optimize import minimize
import mem; DEV = {'EpiRAM':dict(form=1,even=2,whole=1,**broad.dev('EpiRAM (SiGe)',verify=3)),'AlOx':mem.REAL}
SETS = {'펄스':{},'펄스, 잡음':dict(read=.2,thr=.1,leak=.05),'펄스, 때 없음':dict(fresh=0,theta=.003),'펄스, 짧게':dict(tau=4,win=8,rate=8)}      # 이름: speak.cpp의 값
LOGW = np.array([18.536,23.962,2.052,.943,0,1.764,26.358])      # 검색도 신호 하나로: 개발 시드 200~219에서 맞춘 무게
def life(j):
    s,wk,sets = j; wk = dict(wk); dv = DEV.get(wk.pop('소자',None),{}); W = real(s,**wk) if 'name' in wk else world(s,**wk); m = live(W,fair=1,rest=20,**dv); Vo = [voices(m,a,g) for a,g,_ in W['Q']]; r = dict(y=W['y'],c=np.array(W['c']).astype(str),S=senses(W)); r['기억 없음'] = none(W); r['표'] = dated(W,m,Vo); r['검색 스물'] = near(W,20); r['검색, 로그 하나'] = np.log(r['검색 스물']@LOGW+1)[:,:,None]; r['답 하나'] = answer(W,m)
    for n,k in sets.items(): st = []; r[n] = pulses(W,m,st,**k); r['~'+n] = st
    return r
def lives(sets, lo, n, worlds=WORLD):
    with ProcessPoolExecutor(os.cpu_count()) as ex: return {w:list(ex.map(life,[(lo+i,worlds[w],sets) for i in range(n)])) for w in worlds}
def plus(L, M, y, l2=1e-3):      # c·(AI의 로그 점수) + w·기억. 답마다 같은 값이고, 치우침도 없다
    X = np.concatenate([L[:,:,None],M],2); sd = X.reshape(-1,X.shape[2]).std(0)+1e-9; X = X/sd; Y = np.eye(V)[y]
    def f(w): o = X@w; o -= o.max(1,keepdims=True); p = np.exp(o); p /= p.sum(1,keepdims=True); return -np.log(p[np.arange(len(y)),y]+1e-12).mean()+l2*(w@w)/2,np.einsum('nv,nvd->d',p-Y,X)/len(y)+l2*w
    return minimize(f,np.ones(X.shape[2])*.1,jac=True,method='L-BFGS-B').x/sd
def judge(R, names, nets=(), cut=20, reps=3, say=True):
    ya = np.random.default_rng(5).integers(0,V,6000); ai = MLPClassifier((48,),max_iter=60,random_state=0).fit(senses(dict(s=10**7,y=ya)),ya)
    A = [(w,i,d) for w in R for i,d in enumerate(R[w])]; L = np.concatenate([np.log(ai.predict_proba(d['S'])+1e-6) for *_,d in A]); g = lambda k: np.concatenate([d[k] for *_,d in A]); y,c = g('y'),g('c'); wn = np.concatenate([[w]*len(d['y']) for w,i,d in A]); wi = np.concatenate([[i]*len(d['y']) for w,i,d in A]); tr = wi < cut; te = ~tr; OK = {}
    for n in names:
        M = g(n).astype(float); w = plus(L[tr],M[tr],y[tr]); out = [('더하기',np.concatenate([L[:,:,None],M],2)[te]@w)]
        if n in nets: out.append(('신경망',np.mean([Net(q).fit(L[tr],M[tr],y[tr]).prob(L[te],M[te]) for q in range(reps)],0)))
        for h,o in out:
            ok = OK[n+' / '+h] = (o.argmax(1) == y[te]).astype(float); k,q = c[te],wn[te]
            if say: print(f'{n:14s} {h}',f'{100*np.mean([ok[q==x].mean() for x in R]):.1f}','|',' '.join(f'{x} {100*np.mean([ok[(q==u)&(k==x)].mean() for u in R if ((q==u)&(k==x)).any()]):.1f}' for x in KIND),'|',' '.join(f'{100*ok[q==x].mean():.0f}' for x in R),'| 칸·펄스·거든 단서 '+' '.join(map(str,np.mean([d['~'+n] for *_,d in A],0).round(0))) if '~'+n in A[0][2] else '',flush=True)
    return OK,c[te],wn[te],wi[te]
def diff(OK, c, w, i, p, q, kind=None, seed=0):      # 세계마다 고르게. 구간은 시드를 다시 뽑은 95%
    r = np.random.default_rng(seed); G = [[(OK[p]-OK[q])[(w == x)&(i == j)&((c == kind) if kind else True)] for j in np.unique(i)] for x in dict.fromkeys(w)]; f = lambda: 100*np.mean([np.concatenate([g[j] for j in r.integers(len(g),size=len(g))]).mean() for g in G]); b = [f() for _ in range(2000)]
    print(f"{p} − {q} ({kind or '전체'}) = {100*np.mean([np.concatenate(g).mean() for g in G]):+.1f} [{np.percentile(b,2.5):+.1f}, {np.percentile(b,97.5):+.1f}]",flush=True)
if __name__ == '__main__':
    lo,a,b = map(int,sys.argv[1:4]); N = ['기억 없음','표','검색 스물','검색, 로그 하나','답 하나',*SETS]; net = ['기억 없음','표','검색 스물','검색, 로그 하나','펄스']; R = lives(SETS,lo,a+b); O = judge(R,N,net,cut=a); P = '펄스 / 더하기'
    diff(*O,'펄스 / 신경망','표 / 신경망'); diff(*O,P,'표 / 더하기'); diff(*O,P,'답 하나 / 더하기'); diff(*O,P,'기억 없음 / 더하기','안 겪음'); diff(*O,P,'기억 없음 / 더하기','소식, 못 들음'); diff(*O,'펄스, 잡음 / 더하기',P); diff(*O,'펄스, 때 없음 / 더하기',P); diff(*O,'펄스, 짧게 / 더하기',P); diff(*O,P,'검색, 로그 하나 / 더하기'); diff(*O,'펄스 / 신경망','표 / 신경망','안 겪음')
    for d in ('이상적',*DEV):      # 소자를 바꿔 자란 상태에서
        D = {x:{**WORLD[x],'소자':d} for x in ('기본','버섯')}; print('== 소자',d); O = judge(lives({'펄스, 잡음':SETS['펄스, 잡음']},lo,a+b,D),['표','펄스, 잡음'],['표'],cut=a); diff(*O,'펄스, 잡음 / 더하기','표 / 더하기')
