"""Every number that matters, for one setting after another. Take a part out: which numbers move, and by how much?"""
import sys, time; from pathlib import Path
sys.path.insert(1,str(Path(__file__).resolve().parent.parent/'bioF7Q3One'))
from life1 import *; lot_ = load('lots1','bioF7Q3One/lots.py').go
import numpy as np, one, ctypes as C, subprocess, os
D_ = Path(__file__).resolve().parent; so = D_/'libswitches.so'
if not so.exists() or so.stat().st_mtime < (D_/'switches.cpp').stat().st_mtime: t_ = f'{so}.{os.getpid()}'; subprocess.run(['g++','-O3','-ffp-contract=off','-std=c++17','-shared','-fPIC','-o',t_,str(D_/'switches.cpp')],check=True,stderr=subprocess.DEVNULL); os.replace(t_,so)
L_ = C.CDLL(str(so))
for f_n in ('make','gone','night','step','rd','count','map_'): setattr(getattr(L_,f_n),'argtypes',getattr(one.Y_,f_n).argtypes)
L_.make.restype = C.c_void_p; one.Y_ = L_; one.KI['cut'] = 0      # the same circuit with switches on its parts
def job(j):
    f,a = j
    if f == 'life': r = life1(a); return [r['전체 평균'],r['예외, 셋 넘게'],r['겪은 것, 규칙'],r['비트']]
    if f == 'lot': r = lot_(a); return [r['new'],r['seen'],r['비트']]
    if f == 'bundle': o = bundle(a); return [o['seen'],o['bits']]
    return list(globals()[f](a))
def jobs(k, S, L):
    return dict(삶=[('life',(s,k,'one',{})) for s in S],맥락64=[('life',(s,k,'one',dict(A=256,G=64))) for s in S[:2]],무리32=[('life',(s,k,'one',dict(K=32))) for s in S[:2]],제비=[('lot',('one','lot',i,k)) for i in L],거짓규칙=[('lie',(s,.3,'rule',k)) for s in S[:3]],거짓없음=[('lie',(s,.3,'none',k)) for s in S[:3]],예외=[('odd',(s,k)) for s in S[:3]],
        묶음=[('bundle',(s,1024,8,4,'rule',0,k)) for s in S[:2]],규칙없음=[('bundle',(s,1024,8,4,'none',0,k)) for s in S[:2]],전달4=[('core2',(s,4,0,0,0,k)) for s in S],전달방해=[('core2',(s,2,0,.5,.1,k)) for s in S],전달2=[('core2',(s,2,2,0,0,k)) for s in S])
def panel(V, S=range(4), L=range(0,60,2), tick=True):
    P = [(v,jobs(k,list(S),L)) for v,k in V]; ex = ProcessPoolExecutor(2); it = ex.map(job,[j for _,J in P for g in J.values() for j in g]); base_ = None
    print(f"{'':20s} 삶평균 예외 규칙 비트 | 맥락64 무리32 | 제비새(짝±) 겪은 비트 | 거짓규칙 없음 | 예외2번 3번 | 1024비트 규칙없음비트 | ±4(8번) 방해누락 ±2±2")
    for v,J in P:
        o = {n:np.array([next(it) for _ in g]) for n,g in J.items()}; m = {n:x.mean(0) for n,x in o.items()}; base_ = o if base_ is None else base_; d = o['제비'][:,0]-base_['제비'][:,0]; m_ = m
        print(f"{v:20s} {m['삶'][0]:5.1f} {m['삶'][1]:4.0f} {m['삶'][2]:4.0f} {m['삶'][3]:4.0f} | {m['맥락64'][0]:5.1f} {m['무리32'][0]:5.1f} | {m['제비'][0]:5.1f}({d.mean():+4.1f}±{1.96*d.std()/len(d)**.5:.1f}) {m['제비'][1]:5.1f} {np.median(o['제비'][:,2]):4.0f} | {m['거짓규칙'][0]:4.0f} {m['거짓없음'][0]:4.0f} | {m['예외'][1]:4.0f} {m['예외'][2]:4.0f} | {m['묶음'][1]:4.0f} {m['규칙없음'][1]:4.0f} | {m['전달4'][3]:4.0f} {m['전달방해'][3]:4.0f} {m['전달2'][3]:4.0f}",flush=True)
if __name__ == '__main__': panel(eval(sys.argv[1]))
