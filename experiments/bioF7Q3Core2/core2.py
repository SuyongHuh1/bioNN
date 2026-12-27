"""Core2: Core1 + (1) arriving A signal lingers for a few ticks, (2) a contact keeps hits/visits.
Raw mode only. Nothing here knows experience numbers or the correct answer."""
import sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'bioF7Q3Core1'))
from q3core import Core, frame

def calibrate(ticks):
    """Two delay clusters and their half widths from one pooled onset->B histogram."""
    h, past = [0]*31, []
    for t,(on,bs) in enumerate(ticks):
        past = [p for p in past if t-p <= 30]
        for p in past:
            if t > p: h[t-p] += len(bs)
        if on: past.append(t)
    x = h[1:27]
    bg = sorted(x)[6]                                  # lower quartile: background even with wide peaks
    on = [d for d in range(1,27) if h[d] > bg + 5*bg**.5 + 3]
    runs = []
    for d in on:
        if runs and d-runs[-1][-1] <= 1: runs[-1].append(d)
        else: runs.append([d])
    runs = sorted(sorted(runs, key=lambda r: -sum(h[d]-bg for d in r))[:2])
    if len(runs) < 2: raise ValueError("no two delay clusters")
    return [((r[0]+r[-1])//2, (r[-1]-r[0]+1)//2) for r in runs]

class Core2(Core):
    def __init__(s, delays, w=(0,0), v=0, seed=0, width=8, reliab=True):
        super().__init__(list(delays), 'raw', seed, width)
        s.w = dict(zip(delays, w)); s.v = v; s.reliab = reliab
        s.str = {}                       # (cell, delay, A) -> [hits, visits, confirmed since last visit]
        s.by = defaultdict(set)          # A -> its contacts (index only)
    def _of(s, a, g): return sorted(k for k in s.by[a] if s.cells[k[0]]['g'].get(k[1]) == g)
    def _drop(s, k):
        p,d,a = k; c = s.cells[p]; del s.str[k]; s.by[a].discard(k); c['a'].discard((d,a))
        if not any(e == d for e,_ in c['a']): c['g'].pop(d, None)
        if not c['a']: del s.cells[p]
    def _visit(s, a, g):
        for k in s._of(a, g):
            h = s.str[k]
            if s.reliab and not h[2] and 4*h[0] <= h[1]: s._drop(k)
            else: h[1] += 1; h[2] = 0
    def _launch(s, t, job, left):
        a,g,d,b,y = job
        for k in s._of(a, g):            # already wired: every input lands, fires first, inhibits the rest
            c = s.cells[k[0]]
            if k[1] == d and c['b'] == b and c['y'] == y:
                h = s.str[k]
                if not h[2]: h[0] += 1; h[2] = 1
                return
        super()._launch(t, job, left)
    def _commit(s):
        before = {p: set(c['a']) for p,c in s.cells.items()} if s.heap and s.heap[0][0] == s.t else None
        jobs = [x[4] for x in s.heap if x[0] == s.t]
        super()._commit()
        if before is None: return
        for p,c in list(s.cells.items()):
            for d,a in sorted(c['a'] - before.get(p, set())):
                n = max([s.str[k][1] for k in s._of(a, c['g'][d]) if k in s.str], default=1)
                s.str[p,d,a] = [1, n, 1]; s.by[a].add((p,d,a))   # familiar cue -> new contact starts weak
    def step(s, a=(), g=(), b=(), y=()):
        aa,gg,bb,yy = frame(a,g,b,y); s._commit(); t = s.t
        if aa:
            s.past[t] = (aa,gg,(t%4)//2)
            for x in aa:
                for z in gg: s._visit(x, z)
        if bb:
            port = s._split(bb, 0)
            s.traces[t] = [(x,z,c,u,p) for c in s.delays[0] for d in range(c-s.w[c], c+s.w[c]+1) if t-d in s.past
                           for xs,zs,p in [s.past[t-d]] for x in xs for z in zs for u in bb if p in port[u]]
        if yy:
            dest = s._split(yy, 1)
            for e in range(9-s.v, 9+s.v+1):
                for x,z,d,u,p in s.traces.get(t-e, ()):
                    for q in yy:
                        if p in dest[q]: s._launch(t, (x,z,d,u,q), 1)
        s.traces.pop(t-9-s.v, None); s.past.pop(t-30, None); s.t += 1
        return (aa,gg) if aa else None
    def spikes(s, a, g):
        out = []
        for k in s._of(str(a), str(g)):
            h = s.str[k]
            if not s.reliab or 2*h[0] > h[1]:
                c = s.cells[k[0]]; out.append((k[1], str(k[0]), c['b'], c['y']))
        return sorted(out)

class Table2(Core2):
    """Same window and same hits/visits, but an unlimited exact table instead of cells."""
    def __init__(s,*k,**q): super().__init__(*k,**q); s.tab = defaultdict(dict)
    def _commit(s): pass
    def _visit(s,a,g):
        for e in s.tab[a,g].values(): e[1] += 1; e[2] = 0
    def _launch(s,t,job,left):
        a,g,d,b,y = job; T = s.tab[a,g]
        if (d,b,y) in T:
            e = T[d,b,y]
            if not e[2]: e[0] += 1; e[2] = 1
        else: T[d,b,y] = [1, max([e[1] for e in T.values()], default=1), 1]
    def spikes(s,a,g):
        return sorted((d,'0',b,y) for (d,b,y),e in s.tab[str(a),str(g)].items() if not s.reliab or 2*e[0] > e[1])
