"""Worlds for the growing memory. The delay front end is left out here: each experience arrives as cue, context, outcome."""
import sys, ctypes as C, subprocess, os
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(1,str(HERE.parent/'bioF7Q3Ties'))
from worlds import *
SO_ = HERE/"libgrow.so"
if not SO_.exists() or SO_.stat().st_mtime < (HERE/"grow.cpp").stat().st_mtime: tmp_ = f'{SO_}.{os.getpid()}'; subprocess.run(['g++','-O3','-ffp-contract=off','-std=c++17','-shared','-fPIC','-o',tmp_,str(HERE/"grow.cpp")],check=True); os.replace(tmp_,SO_)
Z = C.CDLL(str(SO_)); f_,i_,p_ = C.c_float,C.c_int,C.c_void_p; Z.make.restype = p_; Z.make.argtypes = [i_]*7+[f_]*7; Z.hand.argtypes = [p_]; Z.gone.argtypes = [p_]; Z.live.argtypes = [p_,i_,i_,i_]; Z.night.argtypes = [p_]; Z.rd.argtypes = [p_,i_,i_]; Z.count.argtypes = [p_,p_]
KN = dict(start=1,both=2,echo=2,wakes=2,up=.1,dn=.1,born=.15,leak=.02,say=.3,grip=.34,trust=1)
NM = ('켜진 세포','굳은 세포','낱말','굳은 낱말','제 접점','가입','맡길 수 있는 접점','깨어남','잠듦')
class Grow:
    def __init__(s, A, G, seed, **k): s.m = Z.make(A,G,seed,*{**KN,**k}.values()); s.id = {}
    def __del__(s): Z.gone(s.m)
    def live(s, a, g, e): Z.live(s.m,a,g,s.id.setdefault(e,len(s.id)))
    def night(s): Z.night(s.m)
    def read(s, a, g): return Z.rd(s.m,a,g)
    def count(s): o = (C.c_int*9)(); Z.count(s.m,o); return dict(zip(NM,o))
def grow(j):
    w,k,s = j; k = dict(k); x = make(s,w); W = {**DEF,**w}; nights = k.pop('nights',W['naps']); m = Grow(x['A'],x['G'],s,**k); n = len(x['ep']); path = []
    for i,(a,g,e,*_) in enumerate(x['ep']):
        m.live(a,g,e)
        if (i+1)*nights//n != i*nights//n: m.night(); path.append(m.count()['굳은 세포'])
    hit = lambda P: 100*st.mean(m.read(*p) == m.id.get(e,-9) for p,e in P); no = 100*st.mean(m.read(*p) < 0 for p,_ in x['new']); out = dict(seen=hit(x['seen']),new=hit(x['new']),no=no,path=path,**m.count()); Z.hand(m.m); c = m.count(); b = x['new'] and hit(x['new']); return {**out,'seen2':hit(x['seen']),'new2':b,'own2':c['제 접점']}
def old(j):
    w,k,s = j; r = run(({**w,'noise':0,'jitter':0},k,s)); return dict(seen=r['seen'],new=r['new'],tnew=r['tnew'])
EXTRA = {'두얼굴K2':dict(faces=1,K=2),'두얼굴K12':dict(faces=1,K=12,A=1024),'맥락3':dict(G=3),'맥락24':dict(G=24,A=256),'두얼굴우연20':dict(faces=1,chance=.2),'다':dict(exc=.05,chance=.1,move=.15,faces=1),'2048':dict(A=2048,K=16)}
WS = {'하나':{},'우연10':dict(chance=.1),'우연30':dict(chance=.3),'예외10':dict(exc=.1),'옮김':dict(move=.3),'무리12':dict(K=12),'두얼굴':dict(faces=1),'두얼굴K8':dict(faces=1,K=8)}
def table(V, S, W=WS):
    with ProcessPoolExecutor(2) as ex:
        for n,w in W.items():
            print(n)
            for v,k in V:
                R = list(ex.map(old if k.get('old') else grow,[(w,{a:b for a,b in k.items() if a != 'old'},s) for s in S])); m_ = lambda c: st.mean(r[c] for r in R)
                print(f"   {v:12s} 새 {m_('new'):5.1f} 겪은 {m_('seen'):5.1f}"+(f" (표 {m_('tnew'):.1f})" if k.get('old') else f" 침묵 {m_('no'):4.1f} | 세포 {m_('켜진 세포'):5.0f}, 굳은 {m_('굳은 세포'):5.0f} 낱말 {m_('굳은 낱말'):5.0f} 제접점 {m_('제 접점'):5.0f} (맡길 {m_('맡길 수 있는 접점'):5.0f}) 가입 {m_('가입'):5.0f} | 맡긴 뒤 겪은 {m_('seen2'):5.1f} 새 {m_('new2'):5.1f} 제접점 {m_('own2'):5.0f} | 밤마다 {[round(st.mean(r['path'][i] for r in R)) for i in range(0,len(R[0]['path']),max(1,len(R[0]['path'])//6))]}"),flush=True)
OLD_ = dict(old=1,ref=3,sheet=0,pure=0,alone=0)
if __name__ == "__main__": table([("Q3-Large+국소",OLD_),("Q3-Ties",dict(old=1)),("자람",{}),("막지 않음",dict(both=1,wakes=1,echo=1)),("메아리 셈",dict(echo=1))],range(int(sys.argv[1]),int(sys.argv[1])+int(sys.argv[2])),{**WS,**EXTRA})
