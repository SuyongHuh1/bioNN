"""Bundling as a race of arrivals. No counting, sorting or picking: overlap is a current, the first cell to fill up fires and
silences the rest. One leak unit per tick, so a single shared pair never fires anything. A new cue cuts off whatever was going on."""
import sys, random
from collections import Counter, defaultdict
from pathlib import Path
from zlib import crc32
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'bioF7Q3Bundle'))
from bundle import *
FULL, HUSH = 64, 2                                              # charge needed to fire; strength of 'same context, other pair'

class Spike(Bundle):
    def __init__(s, *k, **q): super().__init__(*k, **q); s.ep = None; s.no = 0; s.salt = k[3] if len(k) > 3 else 0; s.busy = 0; s.check = None; s.full = FULL; s.spread = s.lose = 0
    def start(s, x): return crc32(f'{s.salt}.{s.no}.{x}'.encode())%16      # membrane noise at the start of a race
    def brim(s, x): return s.full if not s.spread else max(17, int(s.full*(1+s.spread*(crc32(f'{s.salt}.brim.{x}'.encode())%2001/1000-1))))   # each cell its own threshold
    def gone(s, *w): return s.lose and crc32(f'{s.salt}.{s.no}.{w}'.encode())%10000 < 10000*s.lose                                # this pulse never arrives
    # ---- one cascade, phase by phase: each returns the ticks until the next phase
    def _meet(s, a):
        if s.ep: s.ev['cut off'] += 1
        s.no += 1; s.ep = [s.t+1, s._first, a]
    def _go(s):
        while s.ep and s.ep[0] <= s.t:
            _,f,*x = s.ep; s.ep = None; r = f(*x)
            if r: s.ep = [s.t+r[0], *r[1:]]
    def step(s, *k, **q): s._go(); return super().step(*k, **q)
    def lit(s, a): return {(k[0],k[1]): s.cells[k[0]]['g'][k[1]] for k in s.by[a] if s.sure(k)}
    def race(s, S, skip, only_q=False):
        """Pairs in S are lit. Currents run back along contacts; pairs that share a lit context but are not lit push the other way."""
        I = Counter(x for p,d in S for e,x in s.cells[p]['a'] if e == d and x not in skip and s.sure((p,d,x)) and (x[0] == 'Q' or not (only_q or x in s.bun)) and not s.gone(p,d,x))
        ctx = set(S.values()); T = {}
        for x,c in I.items():
            if c < 2: continue
            net = c-1-HUSH*sum(1 for pd,g in s.lit(x).items() if g in ctx and pd not in S and not s.gone(*pd,x))
            if net > 0: T[x] = -((s.start(x)-s.brim(x))//net)
        if not T: return None
        t = min(T.values()); w = sorted(x for x in T if T[x] == t)
        for r in (1,2):                                         # same tick: they jitter and try again
            if len(w) == 1: break
            u = {x: crc32(f'{s.salt}.{s.no}.{r}.{x}'.encode())%16+1 for x in w}; v = min(u.values()); w = [x for x in w if u[x] == v]; t += 1+v
        out = (t, w[0], I[w[0]]) if len(w) == 1 else (t, None, 0)
        if s.check: s.check(s, S, skip, only_q, out)
        return out
    def _first(s, a):
        if a in s.bun: return 1, s._grow, a
        r = s.race(s.lit(a), {a}); return (r[0]+2, s._join, a, r[1], r[2]) if r and r[1] else None
    def _join(s, a, x, c):
        if a in s.bun or (x[0] == 'Q' and x not in s.mem) or (x[0] != 'Q' and x in s.bun): return None
        if x[0] == 'Q': q = x
        else:                                                   # an empty cell hears both cues; pairs hit twice wire to it
            both = s.lit(a).keys() & s.lit(x).keys()
            if len(both) < 2: return None
            q = f'Q{s.nq}'; s.nq += 1; s.bun[x] = [q,c,c]; s.mem[q].add(x); s.ev['made'] += 1
            for pd in sorted(both): s._add((*pd,q), (2,2))
        s.bun[a] = [q,c,c]; s.mem[q].add(a); s.ev['joined'] += 1; return 1, s._grow, a
    def _grow(s, a):
        """Bundle and cue are both on. A cell reached twice (bundle + pair, or two pairs) fires and hits those pairs a second time."""
        if a not in s.bun or not s.ok(s.bun[a]): return None
        q = s.bun[a][0]; S = s.lit(a); has = set(s.lit(q).values()); hear = Counter()
        for p,d in S:
            for e,x in s.cells[p]['a']:
                if e == d and x != a and x[0] != 'Q' and s.sure((p,d,x)): hear[x] += 1
        for (p,d),g in sorted(S.items()):
            if g in has: continue                               # the bundle already lights another pair of this context
            if any(e == d and x in hear and hear[x]+(x in s.mem[q]) >= 2 for e,x in s.cells[p]['a']):
                if (p,d,q) in s.str:                                    # wired anew: answers to older signals no longer count
                    s.str[p,d,q][:2] = [2,2]; s.wait = {x:v-{(p,d,q)} for x,v in s.wait.items()}
                else: s._add((p,d,q), (2,2))
                has.add(g)
        return 4, s._loosen, a
    def _loosen(s, a):
        if a not in s.bun: return None
        q = s.bun[a][0]
        for pd in sorted(s.lit(a).keys() & s.lit(q).keys()): s._drop((*pd,a)); s.ev['let go'] += 1      # reached by both ways
        r = s.race(s.lit(q), {a,q}, True); return (r[0]+2, s._size, a, q, r[1], r[2]) if r and r[1] else None
    def _size(s, a, q, x, c):
        """Both bundles light their own pairs and hear them back: the larger fills first."""
        if x not in s.mem or s.bun.get(a,[0])[0] != q: return None
        t = {z: -((s.start(z)-s.brim(z))//max(1,len(s.lit(z)))) for z in (q,x)}
        return (t[x]+1, s._move, a, q, x, c) if t[x] < t[q] else None
    def _move(s, a, q, x, c):
        if x not in s.mem or s.bun.get(a,[0])[0] != q: return None
        s._leave(a); s.bun[a] = [x,c,c]; s.mem[x].add(a); s.ev['moved'] += 1; return 1, s._grow, a
    def rest(s, rounds, seed=0):
        """Quiet: cues flicker one at a time, each cascade runs to its end. busy = ticks this took."""
        r = random.Random(seed); now = s.t; s.ep = None              # inputs are held; the clock of the outside world waits
        for _ in range(rounds):
            A = sorted(s.met); r.shuffle(A)
            for a in A:
                s._meet(a); n = 0
                while s.ep and n < 40: t = max(s.t, s.ep[0]); s.busy += t-s.t; s.t = t; s._go(); n += 1
                s.ep = None
        s.t = now
