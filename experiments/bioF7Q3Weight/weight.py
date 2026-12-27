"""One number per contact. A signal leaves a trace; if the outcome comes while the trace lasts the contact grows, if the trace
dies first it shrinks. Above half it fires, at the floor it is gone. Same for the contact from a cue to its bundle."""
import sys, random
from collections import deque
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'bioF7Q3Spike'))
from spike import *
TRACE = 33                                                      # longest delay + its lingering + B-to-Y, in ticks
class Unit(dict):
    """Older code writes [hits, visits, ..]; here that is read as a strength between 0 and 1."""
    def __init__(s, at): super().__init__(); s.at = at
    def __setitem__(s, k, v): v = list(v); v[s.at] = v[s.at]/v[s.at+1]; v[s.at+1] = 1; super().__setitem__(k, v)

class Weight(Spike):
    kind = 'soft'                                               # soft: moves a quarter of the way. n: n equal steps up and down
    fail = shake = 0.                                           # write pulses that do nothing; spread of their size
    def __init__(s, *k, **q):
        super().__init__(*k, **q); s.str = Unit(0); s.bun = Unit(1); s.due = deque(); s.hope = {}; s.dice = random.Random(s.salt*13+7)
        if s.kind == 'soft': s.new, s.shy, s.met2, s.floor = .6, .4, .75, .25
        else: n = s.kind; s.new, s.shy, s.met2, s.floor = (n//2+1)/n, (n//2)/n, 1., 0.
    def _move_w(s, h, i, up):
        if s.dice.random() < s.fail: return
        z = 1+s.shake*(2*s.dice.random()-1); w = h[i]
        h[i] = min(1.,max(0., w+z*(.25*(1-w) if up else -.25*w) if s.kind == 'soft' else w+z*(1 if up else -1)/s.kind)); h[i+1] = 1
        if abs(h[i]*1e9-round(h[i]*1e9)) > 0: h[i] = round(h[i],9)
    def _fresh(s, a, g): return 1/(s.shy if any(s.sure(k) for k in s._of(a,g)) or s.via(a,g) else s.new)      # something already answers -> shy start
    def _add(s, k, hv): super()._add(k, hv); s.str[k][0] = s.met2 if hv[0] == 2 else s.new
    def _renew(s, k): s.str[k][:2] = [s.met2,1]; s.wait = {x:v-{k} for x,v in s.wait.items()}
    def _drop(s, k):
        s.wait = {x:v-{k} for x,v in s.wait.items()}; super()._drop(k)
    def _leave(s, a): super()._leave(a); s.hope = {x:v for x,v in s.hope.items() if x[0] != a}
    def _late(s, w):
        """The trace of this arrival has died: whatever did not come true gets weaker."""
        for k in sorted(s.wait.pop(w, ())):
            if k in s.str:
                s._move_w(s.str[k],0,False)
                if s.str[k][0] <= s.floor: s._drop(k)
        if s.hope.pop(w, None) and w[0] in s.bun:
            b = s.bun[w[0]]; s._move_w(b,1,False)
            if b[1] <= .5: s._leave(w[0])
    def _visit(s, a, g):
        s.met[a].add(g); w = (a,g)
        if w in s.wait or w in s.hope: s._late(w)
        s._meet(a); own = s._of(a,g); F = [] if any(s.sure(k) for k in own) else s.via(a,g)
        s.wait[w] = set(own)|set(F); s.due.append((s.t+TRACE,w,s.t))
        if F: s.hope[w] = True
        s.stamp = getattr(s,'stamp',{}); s.stamp[w] = s.t
    def step(s, *k, **q):
        while s.due and s.due[0][0] <= s.t:
            _,w,t0 = s.due.popleft()
            if s.stamp.get(w) == t0: s._late(w); del s.stamp[w]
        return super().step(*k, **q)
    def _launch(s, t, job, left):
        a,g,d,b,y = job; w = (a,g); on = s.wait.get(w, set()); hit = lambda k: k[1] == d and (s.cells[k[0]]['b'],s.cells[k[0]]['y']) == (b,y)
        for k in s._of(a,g):
            if hit(k):
                if k in on: on.discard(k); s._move_w(s.str[k],0,True)
                return Fast._launch(s, t, job, left)
        q = s.bun.get(a)
        for k in (s._of(q[0],g) if q else ()):
            if hit(k) and (k in on or (s.sure(k) and 2*q[1] > 1)):
                if k in on:
                    on.discard(k); s._move_w(s.str[k],0,True)
                    if s.hope.pop(w, None): s._move_w(q,1,True)
                s.flow['asked' if left else 'asked again'] += 1; s.flow['already wired'] += 1; return
        Fast._launch(s, t, job, left)

def audit_weight(m, tab=None):
    bad = [x for x in audit_bundle(m, tab) if 'outside 1..visits' not in x]; say = lambda ok,t: ok or bad.append(t)
    say(all(0 <= h[0] <= 1 and h[1] == 1 for h in m.str.values()) and all(0 <= b[1] <= 1 and b[2] == 1 for b in m.bun.values()), 'strength outside 0..1')
    say(all(h[0] > m.floor for h in m.str.values()), 'contact at the floor still there')
    say(set(m.hope) <= set(m.wait) and all(a in m.bun for a,_ in m.hope), 'hope without a bundle')
    if m.kind != 'soft' and not m.shake: say(all(abs(h[0]*m.kind-round(h[0]*m.kind)) < 1e-6 for h in m.str.values()), 'strength between levels')
    return bad
