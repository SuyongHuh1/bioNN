import sys, statistics as st
from concurrent.futures import ProcessPoolExecutor
from weight import *
import measure
from world import world, live
AUDIT = audit_bundle; LOG = []
ARMS = dict(count='횟수 둘', soft='세기, 연속', five='세기, 5단계', three='세기, 3단계', rough5='5단계, 거친 쓰기', nine='세기, 9단계', fine='세기, 17단계', rough9='9단계, 거친 쓰기')
def make(arm):
    class M(Spike if arm == 'count' else Weight):
        day, done = 0, False
        kind = dict(five=4, three=2, rough5=4, nine=8, fine=16, rough9=8).get(arm,'soft'); fail, shake = (.1,.3) if arm[:5] == 'rough' else (0.,0.)
        def __init__(s,*k,**q):
            super().__init__(*k,**q)
            if arm[:5] == 'rough': s.spread, s.lose = .3, .05
        def nap(s): s.day += 1; Spike.rest(s,1,1000+s.day)
        def rest(s, rounds, seed=0): s.done = True; Spike.rest(s,1,seed)
    if arm != 'count': assert M.kind == dict(soft='soft',five=4,three=2,rough5=4,nine=8,fine=16,rough9=8)[arm]
    return M
def check(m, *k):
    if hasattr(m,'nap') and not m.done: m.nap()
    return (audit_weight if isinstance(m,Weight) else AUDIT)(m,*k)
measure.audit_bundle = check
def one(job): measure.Bundle = make(job[0]); return measure.one(tuple(job[1:]))
W = {'무리 4, 단서 256':(256,8,4,.6,'rule',32,0), '무리 4, 단서 1024':(1024,8,4,.6,'rule',32,0), '무리 64, 단서 1024':(1024,8,64,.6,'rule',32,0), '규칙 없음, 단서 1024':(1024,8,4,.6,'none',32,0), '맥락 128':(64,128,4,.6,'rule',32,0), '예외 10%':(1024,8,4,.6,'rule',32,.1), '겪은 비율 30%':(1024,8,4,.3,'rule',32,0), '무리 4, 단서 4096':(4096,8,4,.6,'rule',32,0)}
def turn(job):
    """Half way through, two of eight contexts change their outcome for every group. Then life goes on."""
    arm,seed,A = job; W1 = world(seed,A,8,4,.6,'rule'); W2 = world(seed+50000,A,8,4,.6,'rule'); r = random.Random(seed); new = {k: (r.choice((7,21)),str(r.randrange(16)),str(r.randrange(8))) for k in range(4)}
    T = dict(W1['truth']); ch = {'2','5'}
    alt = {(k,g): (r.choice((7,21)),str(r.randrange(16)),str(r.randrange(8))) for k in range(4) for g in sorted(ch)}
    for p in T:
        if p[1] in ch: T[p] = alt[W1['grp'][int(p[0])],p[1]]
    m = make(arm)((7,21),(1,1),0,seed,64); bad = []; out = []; live([m],W1,seed,lambda i: bad.extend(check(m)))
    say = lambda P: (100*sum(m.read(*p) == {T[p]} for p in P)/len(P), 100*sum(m.read(*p) == {W1['truth'][p]} for p in P)/len(P))
    C, K = [p for p in W1['times'] if p[1] in ch], [p for p in W1['times'] if p[1] not in ch]; out.append((*say(C),say(K)[0]))
    for rep in range(3):                                          # each round: every known pair once more
        live([m],dict(W1,truth=T,times={p:1 for p in W1['times']}),seed+rep+1,lambda i: bad.extend(check(m)),1); out.append((*say(C),say(K)[0]))
    return out, len(bad)
class Liar(dict):
    """The same world, but now and then something else follows."""
    def __init__(s, truth, p, seed): super().__init__(truth); s.p, s.r = p, random.Random(seed*7+9)
    def __getitem__(s, k): return (s.r.choice((7,21)),str(s.r.randrange(16)),str(s.r.randrange(8))) if s.r.random() < s.p else super().__getitem__(k)
def lie(job):
    arm,seed,A,p,rule = job; W1 = world(seed,A,8,4,.6,rule); m = make(arm)((7,21),(1,1),0,seed,64); bad = []; W2 = dict(W1,truth=Liar(W1['truth'],p,seed),times={k:8 for k in W1['times']})
    live([m],W2,seed,lambda i: bad.extend(check(m))); m.rest(1); bad += check(m); R = [(m.read(*k),W1['truth'][k]) for k in W1['times']]
    return 100*sum(a == {b} for a,b in R)/len(R), 100*sum(b in a for a,b in R)/len(R), len(m.str), len(bad)
def show(tag, R, bit):
    M = lambda f: st.mean(f(x) for x in R); k = M(lambda x:(x['bits']['bundle']-(6-bit)*(x['con']['직접']+x['con']['묶음']+x['con']['구성원']))/x['n'])
    print(f"{tag:14s} 검수 {sum(x['bad'] for x in R)}{[x['why'] for x in R if x['why']][:1] or ''} | 정답 {M(lambda x:x['ok']['회로']):.1f} | 지킴 {M(lambda x:x['keep']):.1f} | 새 조합 {M(lambda x:x['new'][0]):.1f}/{M(lambda x:x['new'][1]):.1f} | 비트 {k:.1f} (색인 {M(lambda x:x['bits']['csr']/x['n']):.1f}) | 접점 쉬기전 {M(lambda x:x['con']['쉬기전']):.0f} 뒤 {M(lambda x:x['con']['직접']+x['con']['묶음']):.0f} 묶음 {M(lambda x:x['q']):.1f} 순도 {M(lambda x:x['pure']):.1f} | {M(lambda x:x['sec']):.0f}s", flush=True); return R
if __name__ == '__main__':
    lo,N = map(int,sys.argv[1:3]); pick = [list(W)[int(i)] for i in sys.argv[3].split(',')] if len(sys.argv) > 3 and sys.argv[3] else list(W); arms = sys.argv[4].split(',') if len(sys.argv) > 4 else list(ARMS)
    with ProcessPoolExecutor(2) as ex:
        for w in pick:
            print('\n==', w); S = {a: show(ARMS[a], list(ex.map(one,[(a,s,*W[w]) for s in range(lo,lo+N)])), dict(count=6,soft=6,five=3,three=2,rough5=3,nine=4,fine=5,rough9=4)[a]) for a in arms}
            for a in arms[1:]:
                f = lambda k: [k(i)-k(j) for i,j in zip(S[a],S[arms[0]])]; g = lambda d: f"{st.mean(d):+.2f} ± {st.stdev(d)/len(d)**.5:.2f}"; print(f"   {ARMS[a]} - {ARMS[arms[0]]}: 정답 {g(f(lambda r:r['ok']['회로']))} | 새 조합 오답 {g(f(lambda r:r['new'][1]))}")
        for rule in ('rule','none'):
            print('\n== 가끔 다른 일이 따라옴 (단서 512, 쌍마다 여덟 번,', '무리 4)' if rule == 'rule' else '규칙 없음)', '바로 답함/답에 듦, 접점')
            base = {}
            for a in arms:
                o = []
                for p in (0,.1,.2,.3): R = list(ex.map(lie,[(a,s,512,p,rule) for s in range(lo,lo+N)])); base.setdefault(p,R); d = [x[0]-y[0] for x,y in zip(R,base[p])]; o.append(f"{100*p:.0f}%: {st.mean(x[0] for x in R):.1f}/{st.mean(x[1] for x in R):.1f}, {st.mean(x[2] for x in R):.0f} ({st.mean(d):+.2f} ± {st.stdev(d)/len(d)**.5:.2f}){' 검수 '+str(sum(x[3] for x in R)) if any(x[3] for x in R) else ''}")
                print(f"{ARMS[a]:14s} "+' | '.join(o), flush=True)
        print('\n== 규칙이 바뀜 (단서 1024, 맥락 여덟 가운데 둘). 바뀐 곳에서 새 답/옛 답, 그대로인 곳')
        base = None
        for a in arms:
            R = list(ex.map(turn,[(a,s,1024) for s in range(lo,lo+N)])); base = base or R; d = [x[0][1][0]-y[0][1][0] for x,y in zip(R,base)]; print(f"{ARMS[a]:14s} 검수 {sum(b for _,b in R)} | 한 번 뒤 새 답의 차이 {st.mean(d):+.2f} ± {st.stdev(d)/len(d)**.5:.2f} | "+' | '.join(f"{('바뀌기 전','한 번 뒤','두 번 뒤','세 번 뒤')[i]} {st.mean(o[i][0] for o,_ in R):.1f}/{st.mean(o[i][1] for o,_ in R):.1f}, {st.mean(o[i][2] for o,_ in R):.1f}" for i in range(4)), flush=True)
