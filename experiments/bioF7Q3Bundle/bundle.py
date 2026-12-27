"""Bundle cells. A bundle is one more presynaptic cell: its contacts live in the same pairs, with the same hits/visits.
Every decision uses only what reaches the cell: arrivals through its own contacts, forwards or backwards."""
import random, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'bioF7Q3Scale'))
from fast import *

class Bundle(Gather):
    def __init__(s, *k, **q):
        super().__init__(*k, **q); s.bun = {}; s.mem = defaultdict(set); s.met = defaultdict(set); s.wait = {}; s.nq = 0; s.ev = Counter()
        # bun: cue -> [bundle, hits, visits].  met: crosspoint cue x context, on once they arrived together.
    ok = staticmethod(lambda h: 2*h[-2] > h[-1])
    def sure(s, k): h = s.str[k]; return 2*h[0] > h[1]
    def out(s, q): return {(k[0],k[1]): s.cells[k[0]]['g'][k[1]] for k in s.by[q] if s.sure(k)}
    def via(s, a, g):
        """What the bundle of this cue would fire for this context (two steps, so later than any direct contact)."""
        b = s.bun.get(a); return [k for k in s._of(b[0], g) if s.sure(k)] if b and 2*b[1] > b[2] else []
    def _add(s, k, hv):
        p,d,x = k; s.cells[p]['a'].add((d,x)); s.str[k] = [*hv,1]; s.by[x].add(k)
    def _leave(s, a):
        """The cue takes back, as its own contacts, what its bundle was keeping for contexts it has met."""
        q,h,v = s.bun.pop(a); s.mem[q].discard(a); s.ev['left'] += 1
        for x in [x for x in s.wait if x[0] == a]: del s.wait[x]
        for k in sorted(s.by[q]):
            g = s.cells[k[0]]['g'][k[1]]
            if s.sure(k) and g in s.met[a] and not any(s.sure(x) for x in s._of(a,g)): s._add((k[0],k[1],a), (1,1))
        if not s.mem[q]:
            for k in sorted(s.by[q]): s._drop(k)
            del s.mem[q], s.by[q]
    def _meet(s, a):
        """Runs whenever the cue arrives, with or without a context."""
        S = {(k[0],k[1]): s.cells[k[0]]['g'][k[1]] for k in s.by[a] if s.sure(k)}; mine = set(S.values())
        def clash(T): return sum(1 for pd,g in T.items() if g in mine and pd not in S)          # same context, other pair: comes back through the context line
        if a not in s.bun:
            c = Counter(x for p,d in S for e,x in s.cells[p]['a'] if e == d and x != a and s.sure((p,d,x)))
            top = sorted((x for x in c if c[x] >= 2), key=lambda x: (-c[x], x[0] != 'Q', x))[:6]
            for x in top:                                                                     # most arrivals first
                if x[0] != 'Q' and x in s.bun: continue
                T = s.out(x)
                if clash(T) > c[x]//2: continue
                if x[0] == 'Q': q = x
                else:
                    q = f'Q{s.nq}'; s.nq += 1; s.bun[x] = [q,c[x],c[x]]; s.mem[q].add(x); s.ev['made'] += 1
                    for pd in sorted(S.keys() & T.keys()): s._add((*pd,q), (2,2))
                s.bun[a] = [q,c[x],c[x]]; s.mem[q].add(a); s.ev['joined'] += 1; break
            else: return
        q = s.bun[a][0]; T = s.out(q); has = set(T.values())
        for (p,d),g in sorted(S.items()):
            if (p,d) not in T and g not in has and any(e == d and s.bun.get(x,[0])[0] == q and x != a and s.sure((p,d,x)) for e,x in s.cells[p]['a']):
                if (p,d,q) in s.str: s.str[p,d,q][:2] = [2,2]
                else: s._add((p,d,q), (2,2))
                T[p,d] = g; has.add(g)                                                        # two members meet in one pair
            if (p,d) in T and s.ok(s.bun[a]): s._drop((p,d,a)); s.ev['let go'] += 1           # reached twice: own contact is spare
        best = Counter(x for p,d in T for e,x in s.cells[p]['a'] if e == d and x[0] == 'Q' and x != q and s.sure((p,d,x)))
        for x,o in sorted(best.items(), key=lambda z: (-z[1],z[0]))[:3]:                      # a larger bundle joins it by the same rule as a first join
            X = s.out(x)
            if o >= 2 and (len(X),x) > (len(T),q) and sum(1 for pd,g in X.items() if g in has and pd not in T) <= o//2:
                s._leave(a); s.bun[a] = [x,o,o]; s.mem[x].add(a); s.ev['moved'] += 1
                for pd in sorted(X):
                    if (*pd,a) in s.str: s._drop((*pd,a))
                break
    def _visit(s, a, g):
        s.met[a].add(g); super()._visit(a, g); s._meet(a); s.wait.pop((a,g), None)
        F = s.via(a,g)
        if F and not any(s.sure(k) for k in s._of(a,g)):
            s.bun[a][2] += 1; s.wait[a,g] = set(F)            # every arriving signal is counted, not only the first
            for k in F:
                h = s.str[k]; h[1] += 1
                if 4*(h[0]+1) <= h[1]: s._drop(k)
        b = s.bun.get(a)
        if b and b[2] >= 4 and 2*b[1] <= b[2]: s._leave(a)
    def _launch(s, t, job, left):
        a,g,d,b,y = job
        for k in s.via(a,g):
            c = s.cells[k[0]]
            if (k[1],c['b'],c['y']) == (d,b,y):
                w = s.wait.get((a,g))
                if w and k in w: s.bun[a][1] += 1; s.str[k][0] += 1; s.str[k][2] = 1; del s.wait[a,g]
                s.flow['asked' if left else 'asked again'] += 1; s.flow['already wired'] += 1; return
        super()._launch(t, job, left)
    def _fresh(s, a, g): return max(super()._fresh(a,g), 2 if s.via(a,g) else 1)
    def _drop(s, k):
        if s.wait and k[2][0] == 'Q': s.wait = {x:v-{k} for x,v in s.wait.items()}
        super()._drop(k)
    def rest(s, rounds, seed=0):
        """No events, no contexts: cues only flicker by themselves."""
        r = random.Random(seed)
        for _ in range(rounds):
            A = sorted(s.met); r.shuffle(A)
            for a in A: s._meet(a)
    def read(s, a, g):
        own = [(k[1],s.cells[k[0]]['b'],s.cells[k[0]]['y']) for k in s._of(a,g) if s.sure(k)]
        return set(own) if own else {(k[1],s.cells[k[0]]['b'],s.cells[k[0]]['y']) for k in s.via(a,g)}

def fade(m):
    """While resting: a contact that was right at most half the time lets go, if something sure already answers for that context."""
    for k in sorted(m.str):
        if k not in m.str or m.sure(k) if hasattr(m,'sure') else 2*m.str[k][0] > m.str[k][1]: continue
        p,d,a = k; g = m.cells[p]['g'][d]
        if a[0] != 'Q' and (any(2*m.str[x][0] > m.str[x][1] for x in m._of(a,g)) or (hasattr(m,'via') and m.via(a,g))): m._drop(k)
def fade_table(t):
    for D in t.tab.values():
        if any(2*e[0] > e[1] for e in D.values()):
            for k in [k for k,e in D.items() if 2*e[0] <= e[1]]: del D[k]

def audit_bundle(m, tab=None):
    bad = [x for x in audit(m, None)]; say = lambda ok,t: ok or bad.append(t)
    say({a for v in m.mem.values() for a in v} == set(m.bun) and all(a in m.mem[b[0]] for a,b in m.bun.items()), 'members != cues that point to a bundle')
    say({k[2] for k in m.str if k[2][0] == 'Q'} <= set(m.mem), 'contact of a bundle that does not exist')
    say(all(1 <= b[1] <= b[2] for b in m.bun.values()), 'bundle hits outside 1..visits')
    say(all(k in m.str for v in m.wait.values() for k in v), 'waiting for a contact that is gone')
    if tab is not None:
        say(all((c['b'],c['y']) in tab.seen.get((a,c['g'][d],d),()) or m.met[a] >= {c['g'][d]} for c in m.cells.values() for d,a in c['a'] if a[0] != 'Q'), 'contact for a context never met')
        say(all(g in m.met[a] for a,g,_ in tab.seen), 'met crosspoint missing')
    return bad
