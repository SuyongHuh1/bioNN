"""Paired over worlds, 95% by 2000 bootstraps of the worlds."""
import pickle, sys, numpy as np
for f in sys.argv[1:]:
    T = pickle.load(open(f+'.pkl','rb')); r = np.random.default_rng(0); W = np.unique(T['기억 없음']['w']); m = lambda n,k: np.array([T[n][k][T[n]['w']==w].mean() for w in W]); print('==',f)
    for b in ('한표 답 하나','한표 언제까지','닮은 경험 다섯','닮은 경험 스물','다 저장하고 이상적으로 정리'):
        o = []
        for k,s in (('ok',100),('nll',1)): d = s*(m('한표 흔적의 때까지',k).astype(float)-m(b,k)); q = np.percentile(d[r.integers(0,len(d),(2000,len(d)))].mean(1),[2.5,97.5]); p = 1 if s > 1 else 3; o.append(f'{d.mean():+.{p}f} [{q[0]:+.{p}f}, {q[1]:+.{p}f}]')
        print(f'증인을 합친 전달 − {b}: 정답 {o[0]} 손실 {o[1]}')
