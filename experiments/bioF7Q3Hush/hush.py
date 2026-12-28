"""The growing sheet behind the same interface as the circuits before it, so that it lives the same worlds, pulse for pulse."""
import sys, ctypes as C, subprocess, os
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(1,str(HERE.parent/'bioF7Q3Ties'))
from worlds import *
SO_ = HERE/'libhush.so'
if not SO_.exists() or SO_.stat().st_mtime < (HERE/'hush.cpp').stat().st_mtime: tmp_ = f'{SO_}.{os.getpid()}'; subprocess.run(['g++','-O3','-ffp-contract=off','-std=c++17','-shared','-fPIC','-o',tmp_,str(HERE/'hush.cpp')],check=True); os.replace(tmp_,SO_)
Z = C.CDLL(str(SO_)); f_,i_,p_ = C.c_float,C.c_int,C.c_void_p; Z.make.restype = p_; Z.wire.argtypes = [p_,p_]; Z.make.argtypes = [i_]*13+[f_]*21; Z.cells.argtypes = [p_,i_,p_,p_]; Z.arm.argtypes = [p_,i_]; Z.arm.restype = f_; Z.words.argtypes = [p_,i_,p_]; Z.gone.argtypes = [p_]; Z.step.argtypes = [p_]+[p_,i_]*4; Z.night.argtypes = [p_]; Z.rd.argtypes = [p_,i_,i_,p_]; Z.count.argtypes = [p_,p_]; Z.map_.argtypes = [p_,p_]
KN = dict(n=2,d1=7,d2=21,by=9,side=40,reach=1,alone=0,wires=4,free=0,holes=1,up=.1,dn=.1,born=.15,leak=.02,say=.3,grip=.34,trust=1,blank=.06,span=12,back=.05,spread=.1,shake=0,fail=0,ebb=.05,part=.2,miss=.7,first=2,stretch=3,draw=.5,tire=.2,fresh=.05)
NM = ('켜짐','굳음','낱말','제접점','가입','깨어남','잠듦')
class Tissue:
    def __init__(s, A, G, seed, **k): s.k = {**KN,**k}; s.A,s.G = A,G; s.m = Z.make(A,G,seed,*s.k.values()); s.buf = (i_*3)(); s.path = []
    def __del__(s): Z.gone(s.m)
    def step(s, a=(), g=(), b=(), y=()):
        q = [(i_*max(1,len(x)))(*sorted({int(z) for z in x})) if x else None for x in (a,g,b,y)]; Z.step(s.m,*[z for v,x in zip(q,(a,g,b,y)) for z in (v,len(set(x)))])
    def nap(s, n=1): [Z.night(s.m) for _ in range(n)]; s.path.append(s.count()['굳음'])
    def read(s, a, g): return {(s.buf[0],str(s.buf[1]),str(s.buf[2]))} if Z.rd(s.m,int(a),int(g),s.buf) else set()
    def count(s): o = (i_*7)(); Z.count(s.m,o); w = (f_*4)(); Z.wire(s.m,w); return {**dict(zip(NM,o)),'가지':w[0],'닿는 곳':w[1],'평균 닿음':w[2],'가지 하나':w[3]}
    def map(s): n = s.k['side']; o = (i_*(n*n))(); Z.map_(s.m,o); return np.array(o).reshape(n,n)
def score(m, x):
    hit = lambda P: 100*st.mean(m.read(*p) == {(e[0],str(e[1]),str(e[2]))} for p,e in P); return dict(seen=hit(x['seen']),new=hit(x['new']),no=100*st.mean(not m.read(*p) for p,_ in x['new']),path=getattr(m,'path',[]),**m.count())
def grow(j): w,k,s = j; x = make(s,w); m = Tissue(x['A'],x['G'],s,**k); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); return score(m,x)
def old(j): w,k,s = j; r = run((w,k,s)); return dict(seen=r['seen'],new=r['new'],tnew=r['tnew'])
OLD_ = dict(old=1,ref=3,sheet=0,pure=0,alone=0)
MORE = {'우연30 밤20':dict(chance=.3,naps=20),'우연30 네배':dict(chance=.3,often=4,naps=20),'옮김 긴뒤':dict(move=.3,late=6),'옮김 긴뒤 밤20':dict(move=.3,late=6,naps=20),'밤20':dict(naps=20),'밤20옮김':dict(naps=20,move=.3),'밤20얼굴K8':dict(naps=20,faces=1,K=8),'얼굴K2':dict(faces=1,K=2),'얼굴K4':dict(faces=1),'맥락3':dict(G=3),'다':dict(exc=.05,chance=.1,move=.15,faces=1,noise=1)}
WS = {'기준':{},'고요':dict(noise=0,jitter=0),'방해1':dict(noise=1),'붐빔':dict(gap=0),'흔들림2':dict(jitter=2),'우연30':dict(chance=.3),'예외10':dict(exc=.1),'옮김':dict(move=.3),'무리12':dict(K=12),'두얼굴K8':dict(faces=1,K=8),'붐빔우연20':dict(gap=0,chance=.2)}
def table(V, S, W=WS):
    with ProcessPoolExecutor(2) as ex:
        for n,w in W.items():
            print(n)
            for v,k in V:
                R = list(ex.map(old if k.get('old') else grow,[(w,{a:b for a,b in k.items() if a != 'old'},s) for s in S])); m_ = lambda c: st.mean(r[c] for r in R)
                print(f"   {v:12s} 새 {m_('new'):5.1f} 겪은 {m_('seen'):5.1f}"+(f" (표 {m_('tnew'):.1f})" if k.get('old') else f" 침묵 {m_('no'):4.1f} | 굳은 세포 {m_('굳음'):5.1f} 켜진 {m_('켜짐'):4.0f} 낱말 {m_('낱말'):4.0f} 제접점 {m_('제접점'):5.0f} 가입 {m_('가입'):5.0f} 가지길이 {m_('가지'):5.1f} 닿는 곳 {m_('닿는 곳'):6.1f} (평생 {m_('평균 닿음'):6.1f}) | 밤마다 {[round(st.mean(r['path'][i] for r in R)) for i in range(0,len(R[0]['path']),max(1,len(R[0]['path'])//6))]}"),flush=True)
WIRE = dict(tire=0,fresh=0)
VS = [('Q3-Wire',WIRE),('조용해짐',{}),('지침만',dict(fresh=0)),('어린 낱말만',dict(tire=0))]
if __name__ == '__main__': table(VS,range(int(sys.argv[1]),int(sys.argv[1])+int(sys.argv[2])),{**WS,**MORE})
