"""Which answer comes first is decided by strength. A contact made after one event charges its cell slowly, so a sure bundle
gets there first; once it has been right again it is the faster one (order). A silent contact that is right climbs two steps
(jump). A bundle's contact leaves a trace even while silent, as own contacts do (dark), and moves in half steps (fine)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'bioF7Q3Pull'))
from pull import *
WALK = 2                                                        # ticks to travel one step. Own contact: one step. Through the bundle: two
class Steady(Pull):
    order = jump = dark = True; fine = 2                                         # order: strength decides who is first. jump: a silent contact that is right again climbs two steps
    lag = staticmethod(lambda w: WALK+1/(w-.5) if w > .5 else 1e9)      # one step: ticks to travel and to fill a cell whose threshold is half strength
    def first(s, a, g):
        """Own contacts and what the bundle says; the later one is silenced. Returns (own, bundle), one of them empty."""
        own = [k for k in s._of(a,g) if s.sure(k)]; via = s.via(a,g)
        if not own or not via: return own, via
        if not s.order: return own, []
        t = min(s.lag(s.str[k][0]) for k in own); u = s.lag(s.bun[a][1])+min(s.lag(s.str[k][0]) for k in via)
        return (own,[]) if t <= u else ([],via)
    def read(s, a, g): o,v = s.first(a,g); return {(k[1],s.cells[k[0]]['b'],s.cells[k[0]]['y']) for k in o+v}
    def _move_w(s, h, i, up):
        again = s.jump and up and h[i] <= .5; super()._move_w(h,i,up)
        if again: super()._move_w(h,i,up)                       # silent, and right again: two pulses
    def _move_q(s, k, up):
        if s.fine == 1: return s._move_w(s.str[k],0,up)
        h = s.str[k]; s.kind *= s.fine; s._move_w(h,0,up); s.kind = type(s).kind      # many cues write here, so each writes half a step
    def _late(s, w):
        for k in [k for k in s.wait.get(w,()) if k[2][0] == 'Q']:
            s.wait[w].discard(k)
            if k in s.str:
                s._move_q(k,False)
                if s.str[k][0] <= s.floor: s._drop(k)
        super()._late(w)
    def _visit(s, a, g):
        s.met[a].add(g); w = (a,g)
        if w in s.wait or w in s.hope: s._late(w)
        s._meet(a); own,F = s.first(a,g); b = s.bun.get(a)
        dark = s._of(b[0],g) if s.dark and b and s.ok(b) and not own else []      # shared contacts leave a trace even while silent, as own ones do
        s.wait[w] = set(s._of(a,g))|set(F)|set(dark); s.due.append((s.t+TRACE,w,s.t)); s.stamp = getattr(s,'stamp',{}); s.stamp[w] = s.t
        if F: s.hope[w] = True
    def _launch(s, t, job, left):
        a,g,d,b,y = job; w = (a,g); on = s.wait.get(w, set()); hit = lambda k: k[1] == d and (s.cells[k[0]]['b'],s.cells[k[0]]['y']) == (b,y)
        q = s.bun.get(a); Q = [k for k in (s._of(q[0],g) if q else ()) if hit(k)]
        hitq = False
        for k in Q:
            if k in on:
                hitq = True
                on.discard(k); s._move_q(k,True)
                if s.hope.pop(w, None): s._move_w(q,1,True)
        for k in s._of(a,g):
            if hit(k):
                if k in on: on.discard(k); s._move_w(s.str[k],0,True)
                return Fast._launch(s, t, job, left)
        if hitq or (any(s.sure(k) for k in Q) and 2*q[1] > 1):
            s.flow['asked' if left else 'asked again'] += 1; s.flow['already wired'] += 1; return
        Fast._launch(s, t, job, left)
ARMS.clear(); ARMS.update(old='Q3-Pull', count='횟수 둘', steady='네 규칙', noorder='순서 뺌', nojump='두 칸 뺌', nodark='회복 뺌', nofine='잘게 뺌', rough='네 규칙, 거침', roughold='Q3-Pull, 거침')
SET = dict(steady=(1,1,1,2), noorder=(0,1,1,2), nojump=(1,0,1,2), nodark=(1,1,0,2), nofine=(1,1,1,1), rough=(1,1,1,2))      # order, jump, dark, fine
import pull
def make(arm, **kw):
    if arm == 'count':
        class C(Spike):
            day, done = 0, False
            def nap(s): s.day += 1; Spike.rest(s,1,1000+s.day)
            def rest(s, rounds, seed=0): s.done = True; Spike.rest(s,1,seed)
        return C
    if arm in ('old','roughold'): return pull.make('two' if arm == 'old' else 'rough', **({'levels':3}|kw))
    P = pull.make('rough' if arm == 'rough' else 'two')
    class M(Steady):
        day, done, by_what, fail, shake, levels = 0, False, P.by_what, P.fail, P.shake, 3
        order, jump, dark, fine = SET[arm]
        def __init__(s,*k,**q):
            super().__init__(*k,**q)
            if arm == 'rough': s.spread, s.lose = .3, .05
        def nap(s): s.day += 1; Pull.rest(s,1,1000+s.day)
        def rest(s, rounds, seed=0): s.done = True; Pull.rest(s,1,seed)
    for k,v in kw.items(): setattr(M,k,v)
    return M
base.make = make; base.ARMS = ARMS; 
def audit_steady(m, tab=None):
    bad = audit_pull(m,tab)
    if getattr(m,'fine',1) > 1 and not m.shake:
        ok = lambda k,h: abs(h[0]*m.kind*(m.fine if k[2][0] == 'Q' else 1)-round(h[0]*m.kind*(m.fine if k[2][0] == 'Q' else 1))) < 1e-6
        if all(ok(k,h) for k,h in m.str.items()): bad = [x for x in bad if x != 'strength between levels']
    return bad
base.audit_weight = audit_steady
