"""Post hoc consistency checks, not a simulation or a replacement for the registry.
Run from anywhere with Python + numpy + pandas. No per-seed outputs.
"""
from pathlib import Path
import math
from fractions import Fraction
import numpy as np
import pandas as pd

src = Path(__file__).resolve().parents[2]/'experiments/bioF7Q3Collective/process/trace/contact'
s = pd.read_csv(src/'out/primary-seeds.csv')
m = pd.read_csv(src/'out/means.csv')
assert len(s) == 256*2*8 and not s.duplicated(['seed','arm','mult']).any()
assert sorted(s.seed.unique()) == list(range(98401,98657))
assert s.mult.isin([16,32]).all() and s.structure.eq(0).all()
assert s.env.eq('both').all() and s['mix'].eq('noBB').all() and s.d.eq(0).all()
keys = ['once','S3E6','S3E24','mix24','both','slip','slip12']
avg = m.query("run=='main' and structure==0 and mult in [16,32]").set_index(['mult','arm'])
raw = s.groupby(['mult','arm'])[keys].mean()
assert len(raw)==len(avg)==16
np.testing.assert_allclose(raw.values,avg.loc[raw.index,keys].values,rtol=0,atol=5.1e-6)
np.testing.assert_allclose(s[keys]*12,np.rint(s[keys]*12),rtol=0,atol=1.e-7)
print("Matched 16 and 32 blocks, 256 seeds, eight arms, seven fields.")
rng = np.random.default_rng(20270102)
draw = rng.integers(0,256,(10000,256))
def row(label,x):
    t=x[draw].mean(axis=1)*100/12
    a,b=np.quantile(t,[.025,.975])
    print(f'{label:25} {x.mean()*100/12:8.3f} [{a:8.3f}, {b:8.3f}]')
for b in (16,32):
    print('Blocks',b,'relation visits',3*(512*b+1))
    v={}
    for name in ['S3E6','S3E24','mix24','once']:
        q=s[s.mult==b].pivot(index='seed',columns='arm',values=name).sort_index()
        t=np.rint(q.contact.to_numpy()*12)
        row(name,t)
        print('  successes',int(t.sum()),'/ 3072, all twelve',int((t==12).sum()),'/ 256')
        for ctrl in ['scene','-move','gain1']:
            diff=t-np.rint(q[ctrl].to_numpy()*12)
            row('  contact minus '+ctrl,diff)
            if ctrl=='-move': v[name]=diff
    row('shift effect mix24-S3E24',v['mix24']-v['S3E24'])
print('All values in percent or percentage points. Paired percentile CIs are exploratory.')
print('mix24 and S3E24 match length but change stimulus counts and ordering together.')
# Conditional on a candidate vote from an independent, uniform K-symbol process.
# Count equal and unequal pairs, not decoded accuracy or the probability of a link.
for k in (2,3,4):
    signed=Fraction(sum(1 if i!=j else -1 for i in range(k) for j in range(k)),k*k)
    assert signed==1-Fraction(2,k)
    print('K',k,'uniform independent, mean signed target',signed)
# Shortest triggering pattern on one edge is i,j,j,i with j changing.
alpha=Fraction(4,5)**3/128
def best(n):
    return 1-(1-alpha)**n
assert best(26)<=Fraction(1,10)<best(27)
print('optimistic weight ceilings with 26 or 27 votes',float(best(26)),float(best(27)))
for d in (0,.05,.1,.2):
    h=0 if d==0 else -d*math.log2(d)-(1-d)*math.log2(1-d)
    print('fair independent bits; error',d,'minimum state bits per bit',round(1-h,5))
