import random
from collections import defaultdict
def world(seed, A, G, K, frac, rule, noise=.25, n=1, exc=0):
    """rule: 'rule' cues fall in K hidden groups, 'none' every pair is its own, 'mix' first 2/3 grouped."""
    r = random.Random(seed*7+1); ev = lambda: (r.choice((7,21)), str(r.randrange(16)), str(r.randrange(8)))
    cut = dict(rule=A, none=0, mix=2*A//3)[rule]; grp = [i%K for i in range(A)]; r.shuffle(grp); f = {(k,g): ev() for k in range(K) for g in range(G)}
    truth = {(str(a),str(g)): f[grp[a],g] if a < cut else ev() for a in range(A) for g in range(G)}
    if exc:                                              # some members break their group's rule
        q = random.Random(seed*7+5); truth = {p: ev() if q.random() < exc else v for p,v in truth.items()}
    times = {p: r.choice((1,2,3,4)) for p in truth if r.random() < frac}
    return dict(truth=truth, times=times, grp=grp, cut=cut, A=A, G=G, K=K, noise=noise, n=n)
def live(nets, W, seed, check=None, parts=4):
    r = random.Random(seed*7+2); todo = [p for p,c in W['times'].items() for _ in range(c)]; r.shuffle(todo); F = defaultdict(lambda:[(),(),[],[]]); t = 30; marks = set()
    for i,(a,g) in enumerate(todo):
        d,b,y = W['truth'][a,g]; j = r.randint(-W['n'],W['n']); F[t][0],F[t][1] = a,g; F[t+d+j][2].append(b); F[t+d+j+9][3].append(y)
        if r.random() < W['noise']: q = t+r.randint(1,30); F[q][2].append(str(r.randrange(16))); F[q+9][3].append(str(r.randrange(8)))
        t += r.randint(4,19)
        if i%(len(todo)//parts+1) == 0: marks.add(t)
    for i in range(t+90):
        x = F.pop(i,None)
        for m in nets: m.step(*x) if x else m.step()
        if check and (i in marks or i == t+89): check(i)
