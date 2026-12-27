"""Healthy circuit passes, planted faults are caught, and every race is replayed tick by tick with the value as charge already held."""
import copy
from pull import *
from world import world, live
src = (Path(__file__).resolve().parent.parent/'bioF7Q3Spike'/'verify.py').read_text(); exec(src[src.index('N = Counter()'):src.index('for seed,A,G,K,rule')])
for A,G,K,rule in [(128,8,4,'rule'),(48,8,48,'none'),(32,32,4,'rule'),(96,8,4,'mix')]:
    W = world(3,A,G,K,.6,rule); m = make('heat')((7,21),(1,1),0,3,32); m.check = ticks; b = []; live([m],W,3,lambda i: b.extend(base.check(m))); m.rest(1); b += audit_pull(m); print(rule, '검수', b or '통과', '| 묶음', len(m.mem), '값', sorted(round(m.warm(q),2) for q in m.mem)[-4:])
    if A == 128: keep = m
print('경주 대조', dict(N)); keep.check = None; q = sorted(keep.mem)[0]
def f1(x): x.heat['Q999'] = (.5,x.now())
def f2(x): x.heat[q] = (1.5,x.now())
def f3(x): x.heat[q] = (.9,x.now()+90000)
def f4(x): x.mem[q].clear()
for i,f in enumerate([f1,f2,f3,f4],1): x = copy.deepcopy(keep); f(x); r = audit_pull(x); print(f'고장 {i}', '잡음' if r else '놓침', r[:1])
