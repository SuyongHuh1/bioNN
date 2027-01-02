"""Q3-Final. model(A,G,seed) is Q3-Join's present model with contacts between cues. OFF is Q3-Join itself through the same library."""
import sys,ctypes as C; from pathlib import Path; HERE_=Path(__file__).resolve().parent; sys.path[:0]=[str(HERE_.parent/'bioF7Q3Join')]
import join as J; from join import *; from model import MODEL,BEFORE
L=C.CDLL(str(HERE_/'libfinal.so')); L.make.restype=L.copy_.restype=C.c_void_p; L.make.argtypes=[C.c_int,C.c_int,C.c_int,C.c_void_p]; L.copy_.argtypes=[C.c_void_p,C.c_int]; L.gone.argtypes=[C.c_void_p]; L.live.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int]; L.out.argtypes=L.count.argtypes=L.ties.argtypes=L.tally.argtypes=[C.c_void_p,C.c_void_p]; L.tell.argtypes=[C.c_void_p,C.c_int,C.c_int,C.c_void_p]
J.LJ=L; J.KEY=KEY=J.KEY+('rel','relR','relth','rell','share','move','revive','surety','doubt','usual'); assert len(KEY)==L.size_()
J.VEC.update(rel=0,relR=128,relth=.1,rell=0,share=7/16,move=1,revive=0,surety=1,doubt=0,usual=0)
def ties(m): o=np.zeros(m.A*m.A,np.float32); L.ties(m.p,o.ctypes.data); o=o.reshape(m.A,m.A); return o+o.T
def tally(m): o=np.zeros(2); L.tally(m.p,o.ctypes.data); return o

OFF=dict(MODEL); FINAL=dict(MODEL,rel=1,usual=1)      # the final model: nothing of Q3-Join is changed. usual: chance that two words of mine far apart differ, the zero point of every contact
FIRST=dict(MODEL,rel=1)      # the first version, zero point fixed at one half: right only when there are two answers
CALM=dict(FINAL,revive=1,surety=1,doubt=1)      # an option: one lonely word does not overturn an emptied contact; slower to take real news heard once
def model(A,G,seed,device='FeFET (HZO)',**k): return Join(A,G,seed,device,**{**FINAL,**k})
