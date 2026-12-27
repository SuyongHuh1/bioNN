"""One value per bundle cell: how often it fired lately. It climbs when a member lights the bundle and leaks by itself.
The value is charge the cell already holds, so it counts in every race that cell takes part in (wide) or only when two bundles
compare their size (not wide)."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'bioF7Q3Weight'))
import life as base
from weight import *
class Pull(Weight):
    kind = 8; by_what = 'heat'                                  # heat, none, fixed (a meaningless constant rank), members (counts them: not local)
    tau, up, lead, levels, wide = 8000, .125, 32, 63, True
    def __init__(s, *k, **q): super().__init__(*k, **q); s.heat = {}; s.slept = 0; s.way = Counter()
    def now(s): return s.t+s.slept
    def warm(s, q): h,t = s.heat.get(q,(0.,0)); return h*math.exp((t-s.now())/s.tau)
    def ahead(s, q):
        if s.by_what == 'none': return 0
        if s.by_what == 'fixed': return s.lead*(crc32(f'{s.salt}.rank.{q}'.encode())%(s.levels+1))//s.levels
        if s.by_what == 'members': return s.lead*len(s.mem[q])/max(len(v) for v in s.mem.values())
        return s.lead*round(s.levels*s.warm(q))//s.levels
    def start(s, x):
        z = super().start(x); return min(z+s.ahead(x), s.brim(x)-1) if s.wide and x[0] == 'Q' and x in s.mem else z
    def _meet(s, a):
        b = s.bun.get(a)
        if b and s.ok(b): h = s.warm(b[0]); s.heat[b[0]] = (h+s.up*(1-h), s.now())      # the cue lights its bundle
        super()._meet(a)
    def _leave(s, a):
        q = s.bun[a][0]; super()._leave(a)
        if q not in s.mem: s.heat.pop(q, None)                  # an empty cell goes back to rest
    def _loosen(s, a):
        r = super()._loosen(a); s.way['','만남','' if r else '없음'] += 1; return r
    def _size(s, a, q, x, c):
        if x not in s.mem or s.bun.get(a,[0])[0] != q: return None
        t = {z: max(1,-((s.start(z)+(0 if s.wide else s.ahead(z))-s.brim(z))//max(1,len(s.lit(z))))) for z in (q,x)}; same = len(s.lit(q)) == len(s.lit(x)); win = t[x] < t[q]
        s.way['비김' if same else '쌍이 다름', '큰 쪽' if len(s.mem[x]) > len(s.mem[q]) else '작은 쪽', '감' if win else '남음'] += 1
        return (t[x]+1, s._move, a, q, x, c) if win else None
    def rest(s, *k, **q): n = s.busy; super().rest(*k, **q); s.slept += s.busy-n
def audit_pull(m, tab=None):
    bad = audit_weight(m, tab)
    if not set(m.heat) <= set(m.mem): bad.append('activity of a bundle that is gone')
    if not all(0 <= m.warm(q) <= 1 for q in m.mem): bad.append('activity outside 0..1')
    return bad
ARMS = dict(none='값 없음', heat='자주 켜진 만큼', fixed='고정 순위', members='구성원을 셈', two='자주 켜진 만큼, 2비트', rough='자주 켜진 만큼, 거침')
def make(arm, **kw):
    class M(Pull):
        day, done = 0, False
        by_what = 'heat' if arm in ('rough','two') else arm; levels = 3 if arm == 'two' else 63; fail, shake = (.1,.3) if arm == 'rough' else (0.,0.)
        def __init__(s,*k,**q):
            super().__init__(*k,**q)
            if arm == 'rough': s.spread, s.lose = .3, .05
        def nap(s): s.day += 1; Pull.rest(s,1,1000+s.day)
        def rest(s, rounds, seed=0): s.done = True; Pull.rest(s,1,seed)
    for k,v in kw.items(): assert hasattr(M,k); setattr(M,k,v)
    return M
base.make = make; base.ARMS = ARMS; base.audit_weight = audit_pull
