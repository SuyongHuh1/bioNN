"""Paired over worlds: the richest message of the new circuit against the others. 95% by 2000 bootstraps of the worlds."""
import pickle, numpy as np
for f in ('made','mushroom','soybean','optdigits','zoo'):
    T = pickle.load(open(f+'2.pkl','rb')); r = np.random.default_rng(0); W = np.unique(T['기억 없음']['w']); m = lambda n,k: np.array([T[n][k][T[n]['w']==w].mean() for w in W]); print('==',f)
    for a,b in (('한 표 언제까지','한 표 세기'),('한 표 언제까지','한 표 답 하나'),('한 표 언제까지','Odds 언제까지'),('한 표 언제까지','닮은 경험 다섯'),('한 표 언제까지','닮은 경험 스물')):
        o = []
        for k,s in (('ok',100),('nll',1)): d = s*(m(a,k).astype(float)-m(b,k)); q = np.percentile(d[r.integers(0,len(d),(2000,len(d)))].mean(1),[2.5,97.5]); o.append(f'{d.mean():+.{1 if s>1 else 3}f} [{q[0]:+.{1 if s>1 else 3}f}, {q[1]:+.{1 if s>1 else 3}f}]')
        print(f'{a} − {b}: 정답 {o[0]} 손실 {o[1]}')
