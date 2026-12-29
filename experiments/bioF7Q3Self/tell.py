"""Q3-Odds that says everything it holds. fair=1: one cue, however often it repeats itself, wears a shared word down only once in a row."""
import sys, os, ctypes as C, subprocess; from pathlib import Path
T_ = Path(__file__).resolve().parent
for p in ('bioF7Q3Broad','bioF7Q3Odds'): sys.path.insert(0,str(T_.parent/p))
sys.path.insert(0,str(T_.parent/'bioF7Q3Bench')); import tests, mem; from odds import *; import broad, numpy as np
so5 = T_/'libwork.so'
if not so5.exists() or so5.stat().st_mtime < (T_/'work.cpp').stat().st_mtime: t_ = f'{so5}.{os.getpid()}'; subprocess.run(['g++','-O3','-ffp-contract=off','-std=c++17','-shared','-fPIC','-o',t_,str(T_/'work.cpp')],check=True); os.replace(t_,so5)
L5 = C.CDLL(str(so5))
for f_n in ('make','gone','night','step','rd','count','map_','ties'): getattr(L5,f_n).argtypes = getattr(broad.M_,f_n).argtypes
L5.make.restype = C.c_void_p; L5.doors.argtypes = [C.c_void_p,C.c_void_p]; L5.toll.argtypes = [C.c_void_p,C.c_void_p]; L5.ties.argtypes = [C.c_void_p,C.c_int,C.c_void_p,C.c_void_p]; L5.voices.argtypes = [C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_int]; L5.stood.argtypes = L5.circle.argtypes = L5.voices.argtypes; L5.event.argtypes = [C.c_void_p,C.c_int,C.c_void_p]
def put5(odds=.02, part=3, fair=0, aim=0, echo=0, dim=.1, later=0, age=0, stale=0, wow=0, calm_=.4, gain=0, door=0, slow=0, base=3, g_=.3, rate=.05): SET['broad'] = (L5,KI2,{**KF2,'odds':odds,'part':part,'fair':fair,'aim':aim,'echo':echo,'dim':dim,'later':later,'age':age,'stale':stale,'wow':wow,'calm_':calm_,'gain':gain,'door':door,'slow':slow,'base':base,'g_':g_,'rate':rate})
def voices(m, a, g):
    """[(cell or -1, value, strength, tie, light, agree, disagree, chance, members)]"""
    b = (C.c_float*(9*64))(); n = L5.voices(m.m.m,int(a),int(g),b,64); o = (C.c_int*3)(); out = []
    for i in range(n):
        L5.event(m.m.m,int(b[9*i+1]),o); v = m.back.get((g,(o[1],o[2]))) if o[0] == 7 else None
        if v is not None: out.append((int(b[9*i]),v,*b[9*i+2:9*i+9]))
    return out
def circle(m, a, g, f=None):
    """[(who, value, strength, tie there and back, freshness)]: what the others in my cells still say for themselves"""
    b = (C.c_float*(5*512))(); n = (f or L5.circle)(m.m.m,int(a),int(g),b,512); o = (C.c_int*3)(); out = []
    for i in range(n):
        L5.event(m.m.m,int(b[5*i+1]),o); v = m.back.get((g,(o[1],o[2]))) if o[0] == 7 else None
        if v is not None: out.append((int(b[5*i]),v,*b[5*i+2:5*i+5]))
    return out
def stood(m, a, g): return circle(m,a,g,L5.stood)      # tie 2: that is me
def toll(m): o = (C.c_double*8)(); L5.toll(m.m.m,o); return dict(zip(('본 것, 깨어','본 것, 쉴 때','흐른 것, 깨어','흐른 것, 쉴 때','쓴 것, 깨어','쓴 것, 쉴 때','되돌린 것, 깨어','되돌린 것, 쉴 때'),o))
