from mem import *; import numpy as np, pandas as pd, gzip
def table(n, seed, rows=600):
    """Real data, every column a set of small integers. Rows drawn by lot when there are more than asked for."""
    d = pd.read_csv(HERE/'data'/('Zoo.csv' if n == 'zoo' else f'{n}.tsv.gz'),sep=',' if n == 'zoo' else '\t'); y = 'type' if n == 'zoo' else 'target'; d = d[[c for c in d.columns if c != y]+[y]]
    if n == 'optdigits': d = pd.concat([(d[d.columns[:-1]].astype(float) >= 8).astype(int),d[y]],axis=1)
    d = d.iloc[np.random.default_rng(seed).permutation(len(d))[:rows]]; d = d.loc[:,[c for c in d.columns if d[c].nunique() > 1]]; X = np.stack([pd.factorize(d[c],sort=True)[0] for c in d.columns],1); return X,[int(X[:,g].max())+1 for g in range(X.shape[1])]
SETS = {'zoo':'동물원','lymphography':'림프 조영','spect':'심장 SPECT','breast_cancer':'유방암 재발','soybean':'콩 병해','mushroom':'버섯','optdigits':'손글씨 숫자 (8×8)'}
def life(X, seed, times=1, extra=4, naps=8, **k):
    A,G = X.shape; ep = [(int(a),int(g),int(X[a,g])) for a,g in zip(*np.where(X >= 0))]*times; random.Random(seed*5+1).shuffle(ep); m = Mem(A,G,seed,**k); m.live(ep,naps); m.live([],extra); return m
ask = lambda m,cells: np.array([(-1 if v is None else v) for v in (m.ask(a,g)[0] for a,g in cells)])
