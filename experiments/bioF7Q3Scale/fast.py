"""Q3-Core2 with the same rules but fast enough for tens of thousands of experiences, plus an auditor."""
import random, sys
from collections import Counter, defaultdict
from heapq import heappop
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'bioF7Q3Core2'))
from core2 import Core, Core2, Table2

class Fast(Core2):
    """In Core1's race only three kinds of pairs can reach threshold in time, always in this order:
    same future without context conflict (ticks 1-16), empty pair in B's group (17-32), empty neighbour (33-48).
    So only those are drawn. verify.py checks this against the original loop."""
    def __init__(s, *k, **q):
        super().__init__(*k, **q); s.rng = np.random.default_rng(s.write_rng.randrange(1<<30))
        s.free = [list(range(c*s.width,(c+1)*s.width)) for c in range(16)]; s.pos = {p:p%s.width for p in range(16*s.width)}
        s.fut = defaultdict(set); s.log = defaultdict(Counter); s.flow = Counter()
    def _take(s, p):
        L = s.free[p//s.width]; i = s.pos.pop(p); q = L.pop()
        if q != p: L[i] = q; s.pos[q] = i
    def _give(s, p): L = s.free[p//s.width]; s.pos[p] = len(L); L.append(p)
    def _race(s, a, g, d, b, y):
        pool = [p for p in sorted(s.fut[b,y]) if s.cells[p]['g'].get(d,g) == g]; base = 16
        if not pool: pool, base = s.free[int(b)], 32
        if not pool: pool, base = s.free[(int(b)-1)%16]+s.free[(int(b)+1)%16], 48
        if not pool: return 48, []
        v = s.rng.integers(0,16,len(pool)); w = np.flatnonzero(v == v.max()); t = base-int(v.max())
        for _ in range(2):
            if len(w) == 1: break
            u = s.rng.integers(1,17,len(w)); t += 1+int(u.min()); w = w[u == u.min()]
        return t, [pool[i] for i in w]
    def _launch(s, t, job, left):
        n = len(s.heap); super()._launch(t, job, left); s.flow['asked' if left else 'asked again'] += 1
        if len(s.heap) == n: s.flow['already wired'] += 1
        elif not s.heap or not any(x[1] == s.seq and x[3] for x in s.heap): s.log[job]['no room'] += 1
    def _commit(s):
        group = []
        while s.heap and s.heap[0][0] == s.t: group.append(heappop(s.heap))
        hits = Counter(p for x in group for p in x[3]); retry = []
        for _,_,start,winners,job,left in group:
            a,g,d,b,y = job; ok = 0
            for p in winners:
                if s.last[p] > start or hits[p] > 1: s.log[job]['clash'] += 1; continue
                c = s.cells.get(p)
                if c is None: c = s.cells[p] = dict(b=b,y=y,a=set(),g={}); s._take(p); s.fut[b,y].add(p)
                assert (c['b'],c['y'],c['g'].get(d,g)) == (b,y,g)
                c['g'][d] = g; s.last[p] = s.t; ok += 1
                if (d,a) not in c['a']:
                    n = s._fresh(a,g); c['a'].add((d,a)); s.str[p,d,a] = [1,n,1]; s.by[a].add((p,d,a))
            s.flow['written' if ok else 'not written'] += 1; s.flow['copies'] += max(0,ok-1)
            if not ok and winners and left: retry.append(job)
        for job in retry: s._launch(s.t, job, 0)
    def _fresh(s, a, g): return max([s.str[k][1] for k in s._of(a,g)], default=1)   # familiar cue -> weak start
    def _drop(s, k):
        p,d,a = k; c = s.cells[p]; job = (a,c['g'][d],d,c['b'],c['y']); s.log[job]['erased'] += 1; s.flow['erased'] += 1
        by = (c['b'],c['y']); super()._drop(k)
        if p not in s.cells: s.fut[by].discard(p); s._give(p)

class Gather(Fast):
    """One change: a context contact that is already there adds its own charge. Such pairs fire one window earlier."""
    def _race(s, a, g, d, b, y):
        pool = [p for p in sorted(s.fut[b,y]) if s.cells[p]['g'].get(d) == g]
        if not pool: t,w = super()._race(a,g,d,b,y); return t+16, w
        v = s.rng.integers(0,16,len(pool)); w = np.flatnonzero(v == v.max()); t = 16-int(v.max())
        for _ in range(2):
            if len(w) == 1: break
            u = s.rng.integers(1,17,len(w)); t += 1+int(u.min()); w = w[u == u.min()]
        return t, [pool[i] for i in w]

class TableE(Table2):
    """Unlimited table that forgets by the same rule as the contacts."""
    def _visit(s,a,g):
        T = s.tab[a,g]
        for k in [k for k,e in T.items() if not e[2] and 4*e[0] <= e[1]]: del T[k]
        super()._visit(a,g)

def audit(m, tab=None):
    """Independent recount. Returns the list of broken promises (empty = pass)."""
    bad = []; say = lambda ok,t: ok or bad.append(t)
    con = {(p,d,a) for p,c in m.cells.items() for d,a in c['a']}
    say(con == set(m.str), 'contacts listed in cells != contacts with counters')
    say(con == {k for v in m.by.values() for k in v}, 'contacts != index by cue')
    say(all(c['a'] and {d for d,_ in c['a']} == set(c['g']) for c in m.cells.values()), 'empty pair or orphan context')
    say(all(1 <= h <= v for h,v,_ in m.str.values()), 'hits outside 1..visits')
    fr = [p for L in m.free for p in L]
    say(len(fr)+len(m.cells) == 16*m.width and not set(fr)&set(m.cells), 'free + used != all pairs')
    say({p for v in m.fut.values() for p in v} == set(m.cells) and all((m.cells[p]['b'],m.cells[p]['y']) == k for k,v in m.fut.items() for p in v if p in m.cells), 'index by future wrong')
    f = m.flow; say(f['asked']+f['asked again'] == f['already wired']+f['written']+f['not written']+len(m.heap), 'write requests do not balance')
    if tab is not None: say(all((c['b'],c['y']) in {(b,y) for D in [tab.seen.get((a,c['g'][d],d),())] for b,y in D} for c in m.cells.values() for d,a in c['a']), 'contact for something never requested')
    return bad
class Seen(TableE):
    def __init__(s,*k,**q): super().__init__(*k,**q); s.seen = defaultdict(set)
    def _launch(s,t,job,left): a,g,d,b,y = job; s.seen[a,g,d].add((b,y)); super()._launch(t,job,left)
