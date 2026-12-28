"""The circuit alone, on the same three seeds: as it is, with the real device, with the joining line at 67% and 87%. Then how often two unrelated rows agree."""
import json, numpy as np; from pathlib import Path
D = {n:{t:{s:{(l,c):v for l,c,v in r} for s,r in g} for t,g in json.load(open(f'{n}.json')).items()} for n in ('main','real','line67','line87')}; S = [1200000,1200001,1200002]
print(f"{'':52s}{'그대로':>8s}{'실제 소자':>8s}{'선 67%':>9s}{'선 87%':>9s}")
for t in D['main']:
    for k in D['main'][t][S[0]]:
        if k[1].startswith('회로') and any(t in D[n] for n in ('real','line67')): print(f'{t} {k[0]+(k[1][2:] if len(k[1])>2 else ""):50s}'+''.join(f"{np.mean([D[n][t][s][k] for s in S]):10.1f}" if t in D[n] else f"{'':10s}" for n in D))
from tests import *
print('\n아무 두 줄이 같은 칸의 몫 / 같은 이름표끼리 (%)')
for n in list(SETS)+['mnist']:
    if n == 'mnist': X,y = mnist(S[0],1000); X = X[:,X.max(0)>X.min(0)]
    else: X,V = table(n,S[0]); X,y = X[:,:-1],X[:,-1]
    r = np.random.default_rng(0); i,j = r.integers(0,len(X),(2,40000)); a = (X[i] == X[j]).mean(1); same = y[i] == y[j]; k = i != j; print(f"{SETS.get(n,'MNIST'):20s} 다른 이름표 {100*a[k&~same].mean():.0f}  같은 이름표 {100*a[k&same].mean():.0f}")
