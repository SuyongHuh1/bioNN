"""The circuit of Q3-Broad behind a plain interface: live(list of (cue, context, value)) and ask(cue, context). A value is a small integer; every context has its own set of values.
Each value is a pair of pulses that nothing else in that context uses. Pulses arrive 4 to 19 ticks apart, shaken by one tick, as in every world before."""
import sys, random, math, statistics as st
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent/'bioF7Q3Broad'))
import broad; from broad import *; from collections import Counter, defaultdict
IDEAL = dict(form=1,even=2,whole=1,rho=0,offs=0,spread=0); REAL = dict(form=1,even=2,whole=1,**dev('AlOx/HfO2',verify=3))
so3 = HERE/'libhurt.so'
if not so3.exists() or so3.stat().st_mtime < (HERE/'hurt.cpp').stat().st_mtime: t_ = f'{so3}.{os.getpid()}'; subprocess.run(['g++','-O3','-ffp-contract=off','-std=c++17','-shared','-fPIC','-o',t_,str(HERE/'hurt.cpp')],check=True); os.replace(t_,so3)
H_ = C.CDLL(str(so3))
for f_n in ('make','gone','night','step','rd','count','map_'): getattr(H_,f_n).argtypes = getattr(L_,f_n).argtypes
H_.make.restype = C.c_void_p; H_.hurt.argtypes = [C.c_void_p,C.c_float,C.c_int]; SET['broad'] = (H_,*SET['broad'][1:])
class Mem:
    def __init__(s, A, G, seed=0, gap=(4,19), jitter=1, **k):
        use('broad'); s.m = one.One(A,G,seed,**{**IDEAL,**k}); s.r = random.Random(seed*31+7); s.gap,s.jit = gap,jitter; s.code = {}; s.back = {}; s.A,s.G = A,G
    def sym(s, g, v):
        if (g,v) not in s.code:
            while True:
                c = (s.r.randrange(16),s.r.randrange(1024))
                if (g,c) not in s.back: break
            s.code[g,v] = c; s.back[g,c] = v
        return s.code[g,v]
    def live(s, ep, naps=1):
        """One stretch of life: the experiences in this order, then naps, spread through it."""
        if not ep: s.m.nap(naps); return s
        n = len(ep); F = defaultdict(lambda:[set(),set(),set(),set()]); t = 2; marks = Counter()
        for i,(a,g,v) in enumerate(ep):
            b,y = s.sym(g,v); q = t+7+s.r.randint(-s.jit,s.jit); F[t][0].add(a); F[t][1].add(g); F[q][2].add(b); F[q+9+s.r.randint(-s.jit,s.jit)][3].add(y); t += s.r.randint(*s.gap)
            if i*naps//n != (i+1)*naps//n: marks[t+45] += 1; t += 50
        for i in range(t+5):
            x = F.pop(i,None); s.m.step(*x) if x else s.m.step()
            if marks[i]: s.m.nap(1)
        return s
    def ask(s, a, g):
        """(value or None, did I live this?). More than one answer counts as the first of them that is a value here."""
        e,l = s.m.tell(a,g); v = [s.back.get((g,(int(b),int(y)))) for d,b,y in e if d == 7]; return (v[0] if len(v) == 1 else None),l
    def hurt(s, p, seed=0): H_.hurt(s.m.m,p,seed); return s
    def bits(s): return sum(s.m.bits().values())
