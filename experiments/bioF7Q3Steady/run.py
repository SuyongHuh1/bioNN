"""Worlds that lie, change and hold exceptions, and the quiet ones from before."""
import statistics as st
from steady import *
from concurrent.futures import ProcessPoolExecutor
from life import W, one, turn
from world import world, live
def lie(job):
    """The right answer over the last quarter of life, looked at forty times; not one glance at the end."""
    arm,seed,A,p,rule = job; W1 = world(seed,A,8,4,.6,rule); m = make(arm)((7,21),(1,1),0,seed,64); bad = []; L = dict(W1,truth=base.Liar(W1['truth'],p,seed),times={k:8 for k in W1['times']})
    n = 8*len(W1['times'])*11.5; P = random.Random(seed).sample(list(W1['times']),300); H = []; old = m.step; go = lambda: 100*sum(m.read(*x) == {W1['truth'][x]} for x in P)/len(P); marks = {int(n*(.74+.25*i/40)) for i in range(40)}; c = [0]
    def step(*k,**q):
        old(*k,**q); c[0] += 1
        if c[0] in marks: H.append(go())
    m.step = step; live([m],L,seed,lambda i: bad.extend(base.check(m))); m.step = old; m.rest(1); bad += base.check(m); return st.mean(H), min(H), len(m.str), len(bad)
def odd(job):
    """Real exceptions: 10% of pairs break their group's rule. How often is each kind right, by how many times it was met?"""
    arm,seed = job; X = world(seed,512,8,4,.6,'rule',exc=.1); P = world(seed,512,8,4,.6,'rule')['truth']; m = make(arm)((7,21),(1,1),0,seed,64); bad = []; live([m],X,seed,lambda i: bad.extend(base.check(m))); m.rest(1); c = Counter(); n = Counter()
    for p,k in X['times'].items(): z = ('예외' if X['truth'][p] != P[p] else '보통',k); n[z] += 1; c[z] += m.read(*p) == {X['truth'][p]}
    return {z:100*c[z]/n[z] for z in n}, len(bad+base.check(m))
if __name__ == '__main__':
    lo,N = map(int,sys.argv[1:3]); arms = sys.argv[3].split(','); pick = [list(W)[int(i)] for i in sys.argv[4].split(',')] if len(sys.argv) > 4 and sys.argv[4] else []; S = range(lo,lo+N); only = len(sys.argv) > 5; g = lambda x,y: (lambda d: f"{st.mean(d):+.2f} ± {st.stdev(d)/len(d)**.5:.2f}")([i-j for i,j in zip(x,y)])
    with ProcessPoolExecutor(2) as ex:
        for rule in ('rule','none') if not only else ():
            for p in (.1,.3):
                print(f'\n== {100*p:.0f}%는 다른 일이 따라옴, 단서 512', rule); B = None
                for a in arms if not only else (): R = list(ex.map(lie,[(a,s,512,p,rule) for s in S])); B = B or R; print(f"{ARMS[a]:16s} 검수 {sum(x[3] for x in R)} | 후반 평균 {st.mean(x[0] for x in R):.1f} 가장 낮을 때 {st.mean(x[1] for x in R):.1f} | 차이 {g([x[0] for x in R],[x[0] for x in B])}", flush=True)
        if not only: print('\n== 규칙이 바뀜, 단서 1024. 새 답/옛 답, 그대로인 곳'); B = None
        for a in arms if not only else (): R = list(ex.map(turn,[(a,s,1024) for s in S])); B = B or R; print(f"{ARMS[a]:16s} 검수 {sum(b for _,b in R)} | "+' | '.join(f"{k}번 뒤 {st.mean(o[k][0] for o,_ in R):.1f}/{st.mean(o[k][1] for o,_ in R):.1f}, {st.mean(o[k][2] for o,_ in R):.1f}" for k in range(4))+f" | 한 번 뒤 차이 {g([x[0][1][0] for x in R],[x[0][1][0] for x in B])}", flush=True)
        if not only: print('\n== 진짜 예외 10%, 겪은 횟수마다 (단서 512)'); B = None
        for a in arms if not only else (): R = list(ex.map(odd,[(a,s) for s in S])); B = B or R; print(f"{ARMS[a]:16s} 검수 {sum(b for _,b in R)} | "+' | '.join(f"{z} "+' '.join(f"{k}번 {st.mean(r[z,k] for r,_ in R):.0f}" for k in (1,2,3,4)) for z in ('예외','보통'))+f" | 예외 전체 차이 {g([sum(r['예외',k] for k in (1,2,3,4))/4 for r,_ in R],[sum(r['예외',k] for k in (1,2,3,4))/4 for r,_ in B])}", flush=True)
        for w in pick:
            print('\n==', w); T = {a: base.show(ARMS[a], list(ex.map(one,[(a,s,*W[w]) for s in S])), 4) for a in arms}
            for a in arms[1:]: f = lambda k: g([k(r) for r in T[a]],[k(r) for r in T[arms[0]]]); print(f"   {ARMS[a]} - {ARMS[arms[0]]}: 정답 {f(lambda r:r['ok']['회로'])} | 새 조합 맞음 {f(lambda r:r['new'][0])} 오답 {f(lambda r:r['new'][1])} | 묶음 {f(lambda r:r['q'])}", flush=True)
