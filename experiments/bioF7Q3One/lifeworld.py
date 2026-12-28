"""One circuit, one life, everything in it. Four hidden groups; half of the contexts bring two things instead of one. One pair in twenty breaks its rule, one time in ten something else happens,
timing shakes, strangers pass by. Half way, two of eight contexts change for everybody and one cue in ten changes group. At three quarters, one cue in eight arrives for the first time and meets three contexts only.
The wires sag and the devices are rough throughout."""
import random
from collections import Counter, defaultdict
def world1(s, A=1024, G=8, K=4, frac=.6, exc=.05, chance=.1, move=.1, late=.125):
    r = random.Random(s*13+3); ev = lambda: frozenset((d,r.randrange(16),r.randrange(8)) for d in ((7,21) if r.random() < .5 else (r.choice((7,21)),)))
    g1 = [i%K for i in range(A)]; r.shuffle(g1); f1 = {(k,g):ev() for k in range(K) for g in range(G)}; f2 = {**f1,**{(k,g):ev() for k in range(K) for g in (2,5)}}
    new = set(r.sample(range(A),int(late*A))); mv = set(r.sample([a for a in range(A) if a not in new],int(move*A))); g2 = [(k+r.randrange(1,K))%K if a in mv else k for a,k in enumerate(g1)]
    odd = {(a,g):ev() for a in range(A) for g in range(G) if r.random() < exc and a not in mv and a not in new and g not in (2,5)}; T1 = {(a,g):odd.get((a,g),f1[g1[a],g]) for a in range(A) for g in range(G)}; T2 = {(a,g):odd.get((a,g),f2[g2[a],g]) for a,g in T1}
    old = [p for p in T1 if p[0] not in new and r.random() < frac]; n = {p:r.choice((1,2,3,4)) for p in old}; days = [[p for p in old for _ in range(n[p])],[p for p in old for _ in range(r.choice((1,2,3)))],[(a,g) for a in new for g in r.sample(range(G),3) for _ in range(r.choice((1,2,3)))]]; [r.shuffle(d) for d in days]
    ep = [(a,g,(ev() if r.random() < chance else (T1 if i == 0 else T2)[a,g])) for i,d in enumerate(days) for a,g in d]; met = Counter((a,g) for a,g,_ in ep)
    kinds = {'겪은 것, 규칙':[p for p in old if p[0] not in mv and p not in odd and p[1] not in (2,5)],'겪은 것, 두 가지':[p for p in old if p[0] not in mv and p not in odd and p[1] not in (2,5) and len(T2[p]) == 2],'예외, 셋 넘게':[p for p in old if p in odd and met[p] >= 3],'새 조합':[p for p in T2 if p not in met and p[0] not in mv|new and p not in odd and p[1] not in (2,5)],
        '바뀐 규칙, 겪음':[p for p in old if p[1] in (2,5) and p[0] not in mv],'바뀐 규칙, 새 조합':[p for p in T2 if p not in met and p[1] in (2,5) and p[0] not in mv|new],'옮긴 단서, 겪음':[p for p in old if p[0] in mv],'옮긴 단서, 새 조합':[p for p in T2 if p[0] in mv and p not in met],'늦게 온 단서, 겪음':[p for p in met if p[0] in new],'늦게 온 단서, 새 조합':[p for p in T2 if p[0] in new and p not in met]}
    return dict(ep=ep,T=T2,met=met,kinds=kinds,A=A,G=G)
def drive1(m, ep, r, naps=8, noise=.25, jitter=1, by=9, wake=lambda i: None):
    F = defaultdict(lambda:[set(),set(),set(),set()]); t = 30; marks = {}; n = len(ep)
    for i,(a,g,E) in enumerate(ep):
        F[t][0].add(a); F[t][1].add(g)
        for d,b,y in E: j = r.randint(-jitter,jitter); q = t+d+j; F[q][2].add(b); F[q+by+r.randint(-jitter,jitter)][3].add(y)
        if r.random() < noise: q = t+r.randint(1,30); F[q][2].add(r.randrange(16)); F[q+by][3].add(r.randrange(8))
        if i*naps//n != (i+1)*naps//n: marks[t+3] = i
        t += r.randint(4,19)
    for i in range(t+90):
        x = F.pop(i,None); m.step(*x) if x else m.step()
        if i in marks: m.nap(1); wake(marks[i])
