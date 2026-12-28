"""Thin shell: the circuit lives in circuit.cpp, this only hands it pulses and looks at it from outside."""
import ctypes as C, subprocess, sys, os, numpy as np
from collections import Counter, defaultdict
from pathlib import Path
H = Path(__file__).resolve().parent; SO = H/'libcircuit.so'
if not SO.exists() or SO.stat().st_mtime < (H/'circuit.cpp').stat().st_mtime:
    tmp = f'{SO}.{os.getpid()}'; subprocess.run(['g++','-O3','-march=native','-ffp-contract=off','-std=c++17','-shared','-fPIC','-o',tmp,str(H/'circuit.cpp')],check=True); os.replace(tmp,SO)
L = C.CDLL(str(SO)); f,i,p = C.c_float,C.c_int,C.c_void_p; L.make.restype = p; L.make.argtypes = [i]*6+[f]*4+[i,f,i,f,f,f,f,f,f,f,i,i,i,i,f,f,f,f,i,i,f,i,i,i,i,i,f,i,f,f,i,f,f,f,f,i,i,i,i,i,f,f,f,f,f,f,f,f,i,i,f,i,f]; L.warmth.restype = f
for n in ('probe','vlog','trace','kill','step','nap','rd','members','events','replay','warmth','contacts'): getattr(L,n).argtypes = [p]+{'probe':[i,p],'vlog':[p],'trace':[i,p,i],'step':[p,i]*4,'nap':[i],'rd':[i,i,p],'members':[i,p,p],'events':[p],'replay':[i],'warmth':[i],'contacts':[p,p,i]}.get(n,[])
NAMES = ['','지워짐','묶음을 떠남','이미 이어짐','자리 없음','쓰다 막힘','새 접점','끊김','스스로 이어짐','빈 묶음 없음','묶음 생김','묶음에 듦','놓음','풀림','옮김','겹쳐서 약해짐']
class Local:
    knobs = dict(fail=0,shake=0,spread=0,lose=0,lead=32,tau=32000,drain=2,born=4.5,mstep=.5,hold=24,rho=0,span=80,off=0,dt=.25,echo=1,d1=7,d2=21,by=9,qborn=12,spare=.5,wborn=9,foe=2,pw=1,tag=1,hear=8,one=1,copy=1,line=1,volt=0,part=15,leak=0,ref=0,offs=0,back=0,stay=0,join=0,grow=1,early=0,tire=0,claim=0,mineok=0,path=0,most=0,judge=0,level=.2,sheet=0,part_=1,pure=0,alone=0,dawn=0,rel=0,least=.15,meek=1,teach=1,jstep=.25,conf=0,fade=0)
    def __init__(s, A, G, width, seed=0, n=1, **kw):
        k = {**s.knobs,**kw}; s.A,s.G,s.NQ,s.width = A,G,max(64,min(4096,A//2)),width; s.m = L.make(A,G,width,s.NQ,n,seed,*[k[x] for x in s.knobs]); s.buf = (i*48)()
    def __del__(s): L.kill(s.m)
    def step(s, a=(), g=(), b=(), y=()):
        q = [(i*max(1,len(x)))(*[int(z) for z in ([x] if isinstance(x,str) else sorted(set(x)))]) if x else None for x in (a,g,b,y)]; c = [0 if not x else 1 if isinstance(x,str) else len(set(x)) for x in (a,g,b,y)]
        L.step(s.m,q[0],c[0],q[1],c[1],q[2],c[2],q[3],c[3])
    def nap(s, k=1): L.nap(s.m,k)
    def read(s, a, g): n = L.rd(s.m,int(a),int(g),s.buf); return {(s.buf[3*j],str(s.buf[3*j+1]),str(s.buf[3*j+2])) for j in range(n)}
    def look(s): cap = 4000000 if s.A > 2000 else 600000; o = np.zeros((cap,6),np.int32); w = np.zeros(cap,np.float32); n = L.contacts(s.m,o.ctypes.data,w.ctypes.data,cap); return o[:n],w[:n]
    def members(s, a): q = (i*64)(); w = (f*64)(); n = L.members(s.m,a,q,w); return {q[k]:w[k] for k in range(n)}
    def sheet(s): o = np.zeros((s.G,s.G),np.float32); L.sheet(s.m,o.ctypes.data); return o
    def bundles(s):
        d = defaultdict(set)
        for a in range(s.A):
            for q in s.members(a): d[q].add(a)
        return d
    def ev(s): o = (C.c_long*24)(); L.events(s.m,o); return {NAMES[j]:o[j] for j in range(1,16) if j != 8}|{'밤에 켜짐':o[21]}
def lg(x): return max(1,int(np.ceil(np.log2(max(2,x)))))
def bits(A, G, width, nd, nq, mem, Q, cells, ctx, N, wd=4, wq=5, wm=4, extra=2):
    """Same accounting as before: address + strength per contact, plus cells, membership and the met crosspoints."""
    return (nd*(lg(16*width)+1+wd+lg(A))+A*lg(nd)+nq*(lg(16*width)+1+wq+lg(Q))+Q*(lg(nq)+extra)+mem*(lg(Q)+wm+lg(A))+A*G+7*cells+lg(G)*ctx+cells*lg(nd+nq))/N
def weigh(m, N):
    o,w = m.look(); q = o[:,0] >= m.A; B = m.bundles(); return dict(직접=int((~q).sum()),묶음접점=int(q.sum()),묶음=len(B),비트=bits(m.A,m.G,m.width,int((~q).sum()),int(q.sum()),sum(map(len,B.values())),len(B),len(set(o[:,1])),len({(x[1],x[2]) for x in o}),N))

L.when.argtypes = [p,i,i]; L.when.restype = f; L.widest.argtypes = [p,i]; L.sheet.argtypes = [p,p]
