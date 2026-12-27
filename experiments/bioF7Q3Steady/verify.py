"""Planted faults, the order rule by hand, and the race replay with this circuit."""
import copy
from steady import *
from world import world, live
src = (Path(__file__).resolve().parent.parent/'bioF7Q3Spike'/'verify.py').read_text(); exec(src[src.index('N = Counter()'):src.index('for seed,A,G,K,rule')])
class Told(make('steady')):
    pulses = Counter()
    def _move_w(s,h,i,up): w = h[i]; super()._move_w(h,i,up); s.pulses[('오름' if up else '내림', '절반 이하' if w <= .5 else '절반 위', round((h[i]-w)*s.kind))] += 1
for A,G,K,rule in [(128,8,4,'rule'),(48,8,48,'none'),(32,32,4,'rule'),(96,8,4,'mix')]:
    W = world(3,A,G,K,.6,rule,exc=.1 if rule == 'rule' else 0); m = Told((7,21),(1,1),0,3,32); m.check = ticks; b = []; live([m],W,3,lambda i: b.extend(base.check(m))); m.rest(1); b += audit_steady(m); print(rule, '검수', b or '통과', '| 묶음', len(m.mem))
    if A == 128: keep = m
print('경주 대조', dict(N)); print('쓰기: 방향, 앞 세기, 움직인 칸', dict(sorted(m.pulses.items())))
m = keep; m.check = None; a = next(a for a in sorted(m.bun) if m.bun[a][1] == 1 and any(m.str[k][0] == 1 for k in m.by[m.bun[a][0]])); k = next(k for k in sorted(m.by[m.bun[a][0]]) if m.str[k][0] == 1); g = m.cells[k[0]]['g'][k[1]]; free = next(p for p,c in m.cells.items() if c['g'].get(k[1]) == g and p != k[0]) if any(c['g'].get(k[1]) == g and p != k[0] for p,c in m.cells.items()) else None
for x in list(m._of(a,g)): m._drop(x)
if free is not None:
    for w in (.625,.75,.875): m._add((free,k[1],a),(1,1)); m.str[free,k[1],a][0] = w; o,v = m.first(a,g); print('제 접점의 세기', w, '대 가득 찬 묶음 →', '제 접점' if o else '묶음'); m._drop((free,k[1],a))
def f1(x): x.str[sorted(x.str)[0]][0] = .7
def f2(x): x.str[sorted(x.str)[0]][0] = 1.2
def f3(x): x.mem[sorted(x.mem)[0]].clear()
def f4(x): x.flow['already wired'] += 1
for i,f in enumerate([f1,f2,f3,f4],1): x = copy.deepcopy(m); f(x); r = audit_steady(x); print(f'고장 {i}', '잡음' if r else '놓침', r[:1])
