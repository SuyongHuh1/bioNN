"""Every race of a small life is replayed tick by tick with explicit pulses and membranes; winner and tick must be identical."""
from spike import *
from world import world, live
N = Counter()
def ticks(m, S, skip, only_q, want):
    V, fired, t = {}, [], 0; branch = defaultdict(list); ctx = {}
    for (p,d,x) in m.str:
        if m.sure((p,d,x)): branch[p,d].append(x); ctx[p,d] = m.cells[p]['g'][d]
    I = defaultdict(int); line = {ctx[b] for b in S}                                       # tick 1: lit pairs drive their context lines
    for b,xs in branch.items():                                                           # tick 2: pulses run back along every sure contact
        for x in xs:
            if x in skip or (x[0] != 'Q' and (only_q or x in m.bun)): continue
            if b in S: I[x] += 1
            elif ctx[b] in line: I[x] -= HUSH
    V = {x: m.start(x) for x in I}
    while not fired and t < 200:
        t += 1
        for x in V: V[x] = V[x]+I[x]-1 if I[x] > 1 else 0
        fired = sorted(x for x in V if V[x] >= FULL)
    for r in (1,2):
        if len(fired) < 2: break
        clock = {x: crc32(f'{m.salt}.{m.no}.{r}.{x}'.encode())%16+1 for x in fired}; t += 1; got = []
        while not got: t += 1; clock = {x: c-1 for x,c in clock.items()}; got = sorted(x for x,c in clock.items() if c == 0)
        fired = got
    have = (t, fired[0] if len(fired) == 1 else None); N['같음' if have == want[:2] else '다름'] += 1
for seed,A,G,K,rule in [(0,48,8,4,'rule'),(1,48,8,48,'none'),(2,32,32,4,'rule'),(3,60,8,4,'mix')]:
    W = world(seed,A,G,K,.6,rule); m = Spike((7,21),(1,1),0,seed,32); m.check = ticks; bad = []; live([m],W,seed,lambda i: bad.extend(audit_bundle(m))); m.rest(4,seed); print(rule, '검수', bad+audit_bundle(m) or '통과', '| 묶음', len(m.mem), dict(m.ev))
print('경주 대조', dict(N))
