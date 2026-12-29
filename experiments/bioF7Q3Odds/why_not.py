"""Outside the circuit: after the chance is taken away, how many strangers still pass the line at 1/3? And how many pass against the average of everybody?"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Bench')); from tests import *
from sklearn.metrics import roc_auc_score as auc
print('자료: 남남이 선을 넘는 몫, 우연을 빼기 전 → 뺀 뒤 | 같은 이름표끼리 넘는 몫, 전 → 뒤 | 모두의 평균과 견주면 넘는 몫, 전 → 뒤 | 같은지 가려내는 힘(AUC), 전 → 뒤 | 줄들이 따로 놀 때 기대되는 흔들림 대비 실제 흔들림')
for n in list(SETS)+['mnist','무리 16']:
    r = np.random.default_rng(0)
    if n == 'mnist': X,y = mnist(0,1000); X = X[:,X.max(0)>X.min(0)]
    elif n[0] == '무': X,_,y = rows(600,16,16,r,16)
    else: X,V = table(n,0); X,y = X[:,:-1],X[:,-1]
    p = np.stack([np.bincount(X[:,g],minlength=X.max()+1)/len(X) for g in range(X.shape[1])]); i,j = r.integers(0,len(X),(2,40000)); k = i != j; i,j = i[k],j[k]; same = y[i] == y[j]; P = p[np.arange(X.shape[1]),X]
    def two(M,luck): h,N,e = M.sum(1),M.shape[1],luck.sum(1); return (2*h-(N-h))/(2*h+N-h), (2*(h-e)-(N-h))/np.maximum(1,2*np.abs(h-e)+N-h), (h-e)/(N-e)
    a,b,c = two(X[i]==X[j],P[i]); A = p.argmax(1); a2,b2,_ = two(X==A,P*(X==A)+np.where(X==A,0,p.max(1)))
    M = X[i]==X[j]; q = M[~same]; ratio = q.sum(1).std()/np.sqrt((q.mean(0)*(1-q.mean(0))).sum()); f = lambda z: f'{100*np.mean(z>0):.0f}'
    print(f"{SETS.get(n,n):18s} {f(a[~same])} → {f(b[~same])} | {f(a[same])} → {f(b[same])} | {f(a2)} → {f(b2)} | {auc(same,M.mean(1)):.2f} → {auc(same,c):.2f} | {ratio:.1f}배")
