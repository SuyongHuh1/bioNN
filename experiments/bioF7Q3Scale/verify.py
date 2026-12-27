"""1) fast race = original race (which pairs can win, and how often). 2) auditor catches planted faults."""
import copy, random, statistics as st, sys
from fast import *
from world import world, live
def race_check(seeds=6):
    seen = Counter()
    class Probe(Core2):
        def _race(s,a,g,d,b,y):
            t,w = super()._race(a,g,d,b,y); by = lambda q: [p for p in range(16*s.width) if q(p)]
            same = {p for p,c in s.cells.items() if (c['b'],c['y']) == (b,y) and c['g'].get(d,g) == g}
            e0 = {p for p in range(int(b)*s.width,(int(b)+1)*s.width) if p not in s.cells}
            e1 = {p for q in (-1,1) for p in range((int(b)+q)%16*s.width,((int(b)+q)%16+1)*s.width) if p not in s.cells}
            want = same or e0 or e1; seen['ok' if set(w) <= want and bool(w) == bool(want) else 'BAD'] += 1; return t,w
    R = []
    for seed in range(seeds):
        W = world(seed, 48, 8, 4, .6, 'mix'); row = []
        for C in (Probe, Fast):
            m = C((7,21),(1,1),0,seed,8); live([m], W, seed)
            ok = sum({(d,b,y) for d,_,b,y in m.spikes(*p)} == {W['truth'][p]} for p in W['times'])/len(W['times'])
            row += [100*ok, len(m.str), len(m.cells)]
        R.append(row)
    print('경주 승자 검사', dict(seen)); print('원래 / 빠른 판: 정답 %, 접점, 쓰는 쌍', [round(st.mean(c),1) for c in zip(*R)])
def faults():
    W = world(3, 48, 8, 4, .6, 'mix'); m = Fast((7,21),(1,1),0,3,16); t = Seen((7,21),(1,1),0,3); live([m,t], W, 3)
    print('멀쩡한 회로', audit(m,t) or '통과'); k = sorted(m.str)[5]; p = k[0]
    def f1(x): x.cells[p]['a'].discard(k[1:])
    def f2(x): x.str[k][0] = 99
    def f3(x): x.cells[p]['y'] = 'zz'
    def f4(x): x.free[0].append(p)
    def f5(x): x.flow['written'] += 1
    def f6(x): x.cells[p]['g'][k[1]] = '7' if x.cells[p]['g'][k[1]] != '7' else '6'
    def f7(x): x.by[k[2]].discard(k)
    for i,f in enumerate([f1,f2,f3,f4,f5,f6,f7],1): x = copy.deepcopy(m); f(x); r = audit(x,t); print(f'고장 {i}', '잡음' if r else '놓침', r[:1])
if __name__ == '__main__': race_check(); faults()
