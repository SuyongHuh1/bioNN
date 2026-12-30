"""물음 하나에 회로가 답 줄마다 내보내는 펄스의 길이. 표를 만들지 않는다: speak.cpp가 회로의 상태에 전류를 흘려 얻는다."""
import sys, os, subprocess, ctypes as C; from pathlib import Path
P_ = Path(__file__).resolve().parent; sys.path.insert(0,str(P_.parent/'bioF7Q3Gain')); from gain import *
so = P_/'libspeak.so'
if not so.exists() or so.stat().st_mtime < max((P_/'speak.cpp').stat().st_mtime,(P_.parent/'bioF7Q3Work/work.cpp').stat().st_mtime): t_ = f'{so}.{os.getpid()}'; subprocess.run(['g++','-O3','-ffp-contract=off','-std=c++17','-shared','-fPIC','-o',t_,str(P_/'speak.cpp')],check=True); os.replace(t_,so)
LS = C.CDLL(str(so)); LS.speak.argtypes = [C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int]
KEYS = ('own','mark','mem','rate','quantum','tau','theta','win','read','thr','leak','fresh','most','held')
BASE = dict(own=1.,mark=.5,mem=.06,rate=16,quantum=1,tau=64,theta=.0005,win=32,read=0,thr=0,leak=0,fresh=1,most=2048,held=.7)
def pulses(W, m, stat=None, **k):
    """물음 × 답 넷 × 1. 값은 그 답의 줄이 켜져 있던 시간(칸)"""
    assert set(k) <= set(KEYS); p = {**BASE,**k}; f = (C.c_float*len(KEYS))(*[p[n] for n in KEYS]); e = (C.c_int*64)(); l = (C.c_float*64)(); s = (C.c_double*4)(); o = (C.c_int*3)(); M = np.zeros((len(W['Q']),V,1))
    for i,(a,g,_) in enumerate(W['Q']):
        for j in range(LS.speak(m.m.m,int(a),int(g),f,int(abs(W['s'])%100003),e,l,s,64)):
            L5.event(m.m.m,e[j],o); v = m.back.get((g,(o[1],o[2]))) if o[0] == 7 else None
            if v is not None: M[i,v,0] = max(M[i,v,0],l[j])
    if stat is not None: stat += [s[j]/max(1,s[3]) for j in range(3)]
    return M
