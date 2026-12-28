"""A diagnosis, not a new circuit. Q3-Broad joins a cue to a cell when more than a third of the lines agree (a match counts for two). Here a match counts for w, so the line sits at 1/(1+w)."""
from why import *
import re
def build(w):
    src = (HERE.parent/'bioF7Q3Broad'/'broad.cpp').read_text(); n = src.count('k.even*hit'); assert n == 2; f = HERE/f'libstrict{int(w*1000)}.so'
    if not f.exists(): p = f.with_suffix('.cpp'); p.write_text(src.replace('k.even*hit',f'({float(w)}f)*hit')); subprocess.run(['g++','-O3','-ffp-contract=off','-std=c++17','-shared','-fPIC','-o',str(f),str(p)],check=True); p.unlink()
    L = C.CDLL(str(f)); [setattr(getattr(L,q),'argtypes',getattr(broad.M_,q).argtypes) for q in ('make','gone','night','step','rd','count','map_')]; L.make.restype = C.c_void_p; return L
def strict(w):
    if w == 2: SET['broad'] = (H_,*SET['broad'][1:]); return
    SET['broad'] = (build(w),*SET['broad'][1:])
if __name__ == '__main__':
    s = int(sys.argv[1])
    for w in (2,1,.5,.25,.15,.1):
        strict(w); print(f'-- 같다고 치는 기준 {100/(1+w):.0f}%'); [look(n,s) for n in ('zoo','soybean','mushroom','optdigits','mnist')]
