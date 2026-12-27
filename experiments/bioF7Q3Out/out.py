"""What the memory hands over, and one tiny reader that is identical for every memory.
The memory never decides about unexperienced cues. It only labels: direct / related / how sure / how much overlap / when."""
import random, sys, statistics as st
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'bioF7Q3Core2'))
from core2 import Core2, Table2
sys.path.pop(0)

N, U, X, G, K = 32, 16, 8, 8, 4        # grouped cues, cues without any rule, never-seen cues, contexts, groups
def world(seed, frac=.6):
    r = random.Random(seed); ev = lambda: (r.choice((7,21)), str(r.randrange(16)), str(r.randrange(8)))
    grp = [i%K for i in range(N)]; r.shuffle(grp); f = {(k,g): ev() for k in range(K) for g in range(G)}
    truth = {(str(a),str(g)): f[grp[a],g] if a < N else ev() for a in range(N+U+X) for g in range(G)}
    seen = {p for p in truth if int(p[0]) < N+U and r.random() < frac}
    kind = lambda p: 'new cue' if int(p[0]) >= N+U else ('seen' if p in seen else 'rule' if int(p[0]) < N else 'norule')
    return truth, seen, {p: kind(p) for p in truth}, {p: r.choice((1,2,3,4)) for p in sorted(seen)}, r
def live(nets, truth, times, r, n=1, noise=.25):
    todo = [p for p,c in times.items() for _ in range(c)]; r.shuffle(todo)
    F = defaultdict(lambda:[(),(),[],[]]); t = 30
    for a,g in todo:
        d,b,y = truth[a,g]; j = r.randint(-n,n); F[t][0],F[t][1] = a,g; F[t+d+j][2].append(b); F[t+d+j+9][3].append(y)
        if r.random() < noise: q = t+r.randint(1,30); F[q][2].append(str(r.randrange(16))); F[q+9][3].append(str(r.randrange(8)))
        t += r.randint(4,19)
    for i in range(t+60):
        for m in nets: m.step(*F[i]) if i in F else m.step()

# ---- reading a memory: {event: [direct sureness, visits, related support, siblings, best overlap]}, number of items touched
def read_cells(m, a, g, related=True, shuffle=None):
    C, touch = defaultdict(lambda:[0,0,0,0,0]), 0
    for k in m._of(a,g):
        c = m.cells[k[0]]; h = m.str[k]; e = C[k[1],c['b'],c['y']]; touch += 1
        if h[0]/h[1] > e[0]: e[0], e[1] = h[0]/h[1], h[1]
    if related:
        sure = lambda k: 2*m.str[k][0] > m.str[k][1]
        hit = Counter()
        for k in sorted(m.by[a]):
            if sure(k):
                for d,x in sorted(m.cells[k[0]]['a']):          # back through the contacts of the same cell
                    touch += 1
                    if x != a and d == k[1] and sure((k[0],d,x)): hit[x] += 1
        if shuffle: pool = sorted(set(m.by)-{a}); hit = dict(zip(shuffle.sample(pool,len(hit)), hit.values()))
        for x,h in hit.items():
            for k in m._of(x,g):
                touch += 1
                if sure(k): c = m.cells[k[0]]; e = C[k[1],c['b'],c['y']]; e[2] += h; e[3] += 1; e[4] = max(e[4],h)
    return C, touch
def read_table(m, a, g, hops):
    C = defaultdict(lambda:[0,0,0,0,0]); T = [(x,z,k,e) for (x,z),D in m.tab.items() for k,e in D.items()]; touch = len(T)
    if hops == 0: touch = len(m.tab.get((a,g),()))
    for k,e in m.tab.get((a,g),{}).items(): C[k][0], C[k][1] = e[0]/e[1], e[1]
    ok = [(x,z,k) for x,z,k,e in T if 2*e[0] > e[1]]
    if hops == 1:                                               # one attention step: entries sharing the context
        for x,z,k in ok:
            if z == g and x != a: C[k][2] += 1; C[k][3] += 1; C[k][4] = 1
    if hops == 2:                                               # reader itself searches cues with the same past
        mine = {(z,k) for x,z,k in ok if x == a}; hit = Counter(x for x,z,k in ok if x != a and (z,k) in mine); touch *= 2+len(mine)
        ix = len(m.tab.get((a,g),()))+sum(1 for x,z,k,_ in T if x == a)+sum(1 for x,z,k,_ in T if (z,k) in mine)+sum(1 for x,z,k,_ in T if z == g and x in hit)
        m.indexed = ix                                          # same answer with an index by cue and by outcome
        for x,z,k in ok:
            if z == g and x in hit: e = C[k]; e[2] += hit[x]; e[3] += 1; e[4] = max(e[4],hit[x])
    return C, touch
def feats(C, form):
    keys = sorted(C); tot = sum(C[k][2] for k in keys) or 1; out = []
    if form == 'answer': keys = [k for k in keys if C[k][0] > .5]
    for k in keys:
        c,n,s,q,o = C[k]
        if form == 'answer': f = [1]+[0]*8
        elif form == 'mixed': f = [1, max(c, s/tot), 0,0,0,0,0,0,0]          # same news, label removed
        else: f = [c>0, c, np.log1p(n), s>0, s/tot, np.log1p(s), np.log1p(q), o, c*(s/tot)]
        out.append(f)
    return keys, np.array(out, float).reshape(-1,9)
ARMS = ['table answer','table sure','table 1hop','table 2hop','table index','core answer','core sure','core mixed','core full','core shuffled']
def bits(core, tab):                                             # cue 6, context 3, delay 1, B 4, Y 3, hits 3, visits 3
    n = sum(map(len, tab.tab.values())); ptr = max(1,n-1).bit_length()
    return [len(core.str)*(6+1+3+3)+sum(4+3+3*len(c['g']) for c in core.cells.values()), n*23, n*(23+2*ptr), len(core.cells), 9*len(core.str)]
def collect(job):
    seed, frac, n = job; truth, seen, kind, times, r = world(seed, frac)
    core, tab = Core2((7,21),(n,n),0,seed,32), Table2((7,21),(n,n),0,seed)
    live([core,tab], truth, times, r, n); D = {a:[] for a in ARMS}; sh = random.Random(seed)
    for p in truth:
        full, tf = read_cells(core,*p); sure, ts = read_cells(core,*p,related=False); shf, _ = read_cells(core,*p,shuffle=sh)
        t0,c0 = read_table(tab,*p,0); t1,c1 = read_table(tab,*p,1); t2,c2 = read_table(tab,*p,2)
        for arm,C,form,touch in [('table answer',t0,'answer',c0),('table sure',t0,'all',c0),('table 1hop',t1,'all',c1),('table 2hop',t2,'all',c2),
                ('table index',t2,'all',tab.indexed),('core answer',sure,'answer',ts),('core sure',sure,'all',ts),('core mixed',full,'mixed',tf),('core full',full,'all',tf),('core shuffled',shf,'all',tf)]:
            keys, F = feats(C, form); D[arm].append((kind[p], F, keys.index(truth[p]) if truth[p] in keys else -1, touch))
    D['bits'] = bits(core,tab); return D
def train(rows, steps=600):                                      # 9 weights + 1 'say nothing' bias. Same for every arm.
    M = max(len(F) for _,F,_,_ in rows)+1; A = np.zeros((len(rows),M,10)); mask = np.full((len(rows),M),-1e9); y = np.zeros(len(rows),int)
    for i,(_,F,t,_) in enumerate(rows): A[i,:len(F),:9] = F; mask[i,:len(F)] = 0; A[i,M-1,9] = 1; mask[i,M-1] = 0; y[i] = t if t >= 0 else M-1
    w = np.zeros(10); m = v = 0
    for s in range(1,steps+1):
        z = A@w+mask; P = np.exp(z-z.max(1,keepdims=True)); P /= P.sum(1,keepdims=True); P[np.arange(len(y)),y] -= 1
        g = np.einsum('ij,ijk->k',P,A)/len(y)+1e-4*w; m = .9*m+.1*g; v = .99*v+.01*g*g; w -= .1*(m/(1-.9**s))/(np.sqrt(v/(1-.99**s))+1e-8)
    return w
def main(tr, te, frac, n):
    print(f'== 겪은 조합 {frac:.2f}, 흔들림 ±{n}')
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(collect, [(s,frac,n) for s in range(*tr)])); T = list(ex.map(collect, [(s,frac,n) for s in range(*te)]))
    print('arm | 정답/오답 % : seen, rule, norule, new cue | 전체 (정답-오답) ± 표준오차 | 넘긴 후보 | 살펴본 항목'); S = {}
    for arm in ARMS:
        w = train([x for d in R for x in d[arm]]); per = []
        for d in T:
            c = defaultdict(lambda:[0,0,0])
            for kind,F,t,_ in d[arm]:
                z = np.append(F@w[:9], w[9]); a = int(z.argmax()); e = c[kind]; e[0] += 1
                if a < len(F): e[1] += a == t; e[2] += a != t
            per.append(c)
        S[arm] = [100*(sum(c[k][1]-c[k][2] for k in c)/sum(c[k][0] for k in c)) for c in per]
        cell = lambda k: '/'.join(f'{100*st.mean(c[k][j]/c[k][0] for c in per):.1f}' for j in (1,2))
        print(f'{arm:14s} | '+' '.join(f'{cell(k):>10s}' for k in ('seen','rule','norule','new cue'))+f' | {st.mean(S[arm]):5.1f} ± {st.stdev(S[arm])/len(T)**.5:.1f} | {st.mean(len(x[1]) for d in T for x in d[arm]):.2f} | {st.mean(x[3] for d in T for x in d[arm]):.1f}')
    for a,b in [('core full','core sure'),('core full','table sure'),('core full','table 1hop'),('core full','core mixed'),('core full','core shuffled'),('core full','table index')]:
        q = [x-y for x,y in zip(S[a],S[b])]; print(f'{a} - {b}: {st.mean(q):+.1f} ± {st.stdev(q)/len(q)**.5:.2f}')
    b = [st.mean(d['bits'][i] for d in T) for i in range(5)]; print(f'저장 비트: core 배선 위치를 빼면 {b[0]:.0f}, 접점마다 세포 주소 9비트를 넣으면 {b[0]+b[4]:.0f} (쓰는 쌍 {b[3]:.0f}/512) | table {b[1]:.0f} | table+색인 {b[2]:.0f}')
if __name__ == '__main__':
    v = list(map(int,sys.argv[1:]))
    for frac,n in [(.6,1),(.35,1),(.6,2)]: main(v[:2], v[2:], frac, n)
