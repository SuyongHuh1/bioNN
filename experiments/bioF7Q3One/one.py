"""One circuit, one setting. The same interface as every circuit before it, so that it can live all of their worlds."""
import sys, ctypes as C, subprocess, os, math
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(1,str(HERE.parent/'bioF7Q3Choir'))
import choir as before
from choir import *
HERE = Path(__file__).resolve().parent; SO1 = HERE/'libone.so'
if not SO1.exists() or SO1.stat().st_mtime < (HERE/'one.cpp').stat().st_mtime: tmp_ = f'{SO1}.{os.getpid()}'; subprocess.run(['g++','-O3','-ffp-contract=off','-std=c++17','-shared','-fPIC','-o',tmp_,str(HERE/'one.cpp')],check=True); os.replace(tmp_,SO1)
Y_ = C.CDLL(str(SO1)); Y_.make.restype = C.c_void_p; Y_.make.argtypes = [C.c_int]*3+[C.c_void_p]*2; Y_.gone.argtypes = Y_.night.argtypes = [C.c_void_p]; Y_.step.argtypes = [C.c_void_p]+[C.c_void_p,C.c_int]*4; Y_.rd.argtypes = [C.c_void_p,C.c_int,C.c_int,C.c_void_p]; Y_.count.argtypes = Y_.map_.argtypes = [C.c_void_p,C.c_void_p]
KI = dict(n=2,m=2,d1=7,d2=21,by=9,side=40,pair=2,lose=1,ref=1)
KF = dict(up=.1,leak=.03,say=.2,step=.2,trust=1.5,off=.5,blank=.06,span=12,back=.05,spread=.1,shake=0,fail=0,first=2,stretch=3,tire=.2,crowd=16,busy=.05,tick=1,firm=.8,weak=.6,rho=.02,idle=.001,offs=.03,fade=.4,near_=.7,doubt=.02,hush=.5)
NO = ('켜짐','굳음','낱말','덜 굳은 낱말','제접점','가입','흔적','줄','닿는 곳','평균 닿음','겹침','놓음','되가져옴','전압','최저 전압','못 들림')
assert Y_.sizes() == len(KI)+len(KF), (Y_.sizes(),len(KI)+len(KF))
lg = lambda x: max(1,math.ceil(math.log2(max(2,x))))
class One:
    def __init__(s, A, G, seed=0, **k):
        k = {**KI,**KF,**k}; bad = set(k)-set(KI)-set(KF); assert not bad, bad; s.k,s.A,s.G = k,A,G; s.m = Y_.make(A,G,seed,(C.c_int*len(KI))(*[k[x] for x in KI]),(C.c_float*len(KF))(*[k[x] for x in KF])); s.buf = (C.c_int*12)(); s.path = []
    def __del__(s): Y_.gone(s.m)
    def step(s, a=(), g=(), b=(), y=()):
        a,g = [[x] if isinstance(x,str) else x for x in (a,g)]; q = [(C.c_int*max(1,len(x)))(*sorted({int(z) for z in x})) if x else None for x in (a,g,b,y)]; Y_.step(s.m,*[z for v,x in zip(q,(a,g,b,y)) for z in (v,len({int(z) for z in x}) if x else 0)])
    def nap(s, n=1): [Y_.night(s.m) for _ in range(n)]; s.path.append(s.count()['굳음'])
    def tell(s, a, g): n = Y_.rd(s.m,int(a),int(g),s.buf); return {(s.buf[3*i],str(s.buf[3*i+1]),str(s.buf[3*i+2])) for i in range(n%10)}, n >= 10
    def read(s, a, g): return s.tell(a,g)[0]
    def count(s): o = (C.c_double*16)(); Y_.count(s.m,o); return dict(zip(NO,o))
    def map(s): n = s.k['side']; o = (C.c_int*(n*n))(); Y_.map_(s.m,o); return np.array(o).reshape(n,n)
    def bits(s):
        """Counted as Q3-Bundle and Q3-Scale counted: both directions, every line written once. Strengths 6 bits as there. The mark is one bit for each cue and line."""
        c = s.count(); A,la,lF,lQ = s.A,lg(s.A),lg(c['줄']),lg(c['켜짐']); lG = lg(s.G); n = c['제접점']+c['낱말']
        return dict(제접점=c['제접점']*(lF+6+3+la)+A*lg(c['제접점']),낱말=c['낱말']*(lF+6+lQ)+c['덜 굳은 낱말']*la+c['켜짐']*lg(c['낱말']),가입=c['가입']*(lQ+6+la)+A*lg(c['가입']),흔적=2*A*s.G,줄=c['줄']*(lg(n)+lG+8),팔=4*A)
def index_bits(A, G, n, F): return n*(lg(F)+6)+A*lg(n)+n*lg(A)+F*(lg(n)+lg(G)+8)      # Q3-Scale's dense index over the same n experiences
def lived(m, x): return score(m,x)
def grow1(j): w,k,s = j; x = make(s,w); m = One(x['A'],x['G'],s,**k); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); r = score(m,x); n = len({(a,g) for a,g,*_ in x['ep']}); r['비트'] = sum(m.bits().values())/n; return r
