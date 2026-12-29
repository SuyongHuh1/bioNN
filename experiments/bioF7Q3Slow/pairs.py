"""Paired over worlds, 95% by 2000 bootstraps of the worlds. In points of right answers."""
import pickle, sys, numpy as np
for f in sys.argv[1:]:
    T = pickle.load(open(f+'.pkl','rb')); r = np.random.default_rng(0); W = np.unique(T['기억 없음']['w']); m = lambda n: np.array([T[n]['ok'][T[n]['w']==w].mean() for w in W]); print('==',f); L = '가벼운 흔적의 때까지'
    for b in ('기준 흔적의 때까지','검색, 모두와 견줌','검색, 그래프','검색, 이웃 목록 (40)','검색, 무리 지어 둠','검색, 무리 세 곳'): d = 100*(m(L)-m(b)); q = np.percentile(d[r.integers(0,len(d),(2000,len(d)))].mean(1),[2.5,97.5]); print(f'가벼운 셀 − {b}: {d.mean():+.1f} [{q[0]:+.1f}, {q[1]:+.1f}]')
