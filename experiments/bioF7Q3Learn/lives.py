"""보드와 같은 세계(단서 32, 맥락 8, 무리 2, 값 2, 세포 9). live(시드, 고리)"""
import sys, os; from pathlib import Path; H_ = Path(__file__).resolve().parent; os.chdir(H_.parent/'bioF7Q3Board'); sys.path.insert(0,'.')
import lives as B, ctypes as C, statistics as st
LA = C.CDLL(str(H_/'libana.so')); HOOK = C.CFUNCTYPE(None,C.c_int,C.c_int,C.POINTER(C.c_double),C.POINTER(C.c_double))
for f in ('make','gone','night','step','rd','count','map_','ties'): getattr(LA,f).argtypes = getattr(B.L,f).argtypes
LA.make.restype = C.c_void_p; LA.aud.argtypes = B.L.aud.argtypes; LA.blog.argtypes = B.L.blog.argtypes; LA.solo(1); B.L = LA
NAME = ('들음','옛것만 겪음','한 번도 안 겪음','안 바뀐 칸')
def live(seed, f=None, sums=0): h = HOOK(f) if f else C.cast(None,HOOK); LA.hook(h); LA.sums(sums); k,r,x = B.live(seed); LA.hook(C.cast(None,HOOK)); return r,k,x
