import csv,lzma
from pathlib import Path
import numpy as np
rows=list(csv.DictReader(lzma.open('counts.xz','rt')))
pairs=list(csv.DictReader(open('pairs.csv')))
assert len(rows)==1024 and len(pairs)==512
def score(r):
    n,a,b,c,d,e,m=[int(r[i]) for i in ['N','a','b','c','on','joint','flips']]
    assert n==23552 and d-b==e-c==int(r['sign'])*m
    def corr(b,c):
        tab=np.array([[c,a-c],[b-c,n-a-b+c]],float)
        assert tab.min()>=0
        den=np.prod(tab.sum(0))*np.prod(tab.sum(1))
        return abs(tab[0,0]*tab[1,1]-tab[1,0]*tab[0,1])/np.sqrt(den) if den else 0
    return dict(phi=corr(b,c),active=corr(d,e),rate=a,coinc=c,flip=m,cov=n*c-a*b,absCov=abs(n*c-a*b))
for j,p in enumerate(pairs):
    k=j//32*64+j%32
    A,B=rows[k],rows[k+32]
    assert all(A[h]==B[h]==p[h] for h in ('seed','mirror','fold','k','sign'))
    assert float(A['V'])==float(p['L']) and float(B['V'])==float(p['B'])
    for name,x in score(A).items():
        y=score(B)[name]
        assert float(p[name])==.5+.5*np.sign(x-y)
for label in 'LB':
    r=[a for a in rows if a['source']==label]
    print(label,'arrival rate',np.mean([int(a['a'])/int(a['N']) for a in r]))
for d in csv.DictReader(open('decision.csv')):
    g=[p for p in pairs if p['seed']==d['seed']]
    assert len(g)==128
    def mean(z):return sum(z)/len(g)
    def pick(k):return mean(float(p[k]) for p in g)
    def gain(k):
        return mean((2*float(p[k])-1)*(float(p['L'])-float(p['B'])) for p in g)/2
    assert np.isclose(pick('phi'),float(d['p'])) and np.isclose(gain('phi'),float(d['gain']))
    assert int(d['identity'])==int(pick('phi')>=.6 and pick('phi')>max(pick('coinc'),pick('rate')))
    assert int(d['utility'])==int(gain('phi')>max(0,gain('rate'),gain('coinc'),gain('flip')))
print('PASS')
