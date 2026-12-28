"""Q3-One with every part taken out that nothing missed. use('trim') or use('one') says which circuit the class One builds from then on."""
import sys, ctypes as C, subprocess, os
from pathlib import Path
D_ = Path(__file__).resolve().parent; sys.path.insert(1,str(D_.parent/'bioF7Q3One')); import one
so = D_/'libtrim.so'
if not so.exists() or so.stat().st_mtime < (D_/'trim.cpp').stat().st_mtime: t_ = f'{so}.{os.getpid()}'; subprocess.run(['g++','-O3','-ffp-contract=off','-std=c++17','-shared','-fPIC','-o',t_,str(D_/'trim.cpp')],check=True); os.replace(t_,so)
L_ = C.CDLL(str(so))
for f_n in ('make','gone','night','step','rd','count','map_'): getattr(L_,f_n).argtypes = getattr(one.Y_,f_n).argtypes
L_.make.restype = C.c_void_p
KI = dict(d1=7,d2=21,by=9,side=40,pair=2)
KF = dict(up=.1,leak=.03,say=.2,step=.2,trust=1.5,grain=.25,blank=.06,span=12,back=.05,spread=.1,shake=0,fail=0,first=2,stretch=3,tire=.2,crowd=16,tick=1,firm=.7,rho=.02,idle=.001,offs=.03,fade=.4,near_=.7,hush=.25)
assert L_.sizes() == len(KI)+len(KF),(L_.sizes(),len(KI)+len(KF))
SET = dict(one=(one.Y_,one.KI,one.KF),trim=(L_,KI,KF))
def use(w): one.Y_,one.KI,one.KF = SET[w]
