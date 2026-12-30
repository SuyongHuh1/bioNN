"""Q3-Audit: 기여점을 흔드는 네 가지를 채택 회로(fair=1)로 잰다. python3 audit.py rivals|noise|tag|small lo n"""
import sys, os, re, subprocess, ctypes as C, random, statistics as st, math
from pathlib import Path
E=Path(os.environ.get('EXP',str(Path(__file__).resolve().parent.parent))); H=Path(__file__).resolve().parent; part,lo,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
sys.argv=[sys.argv[0]]
sys.path[1:1]=[str(E/'bioF7Q3Odds'),str(E/'bioF7Q3One')]
from odds import *; from life1 import *; sys.path.append(str(E/'bioF7Q3Work')); import tell, broad, one
from concurrent.futures import ProcessPoolExecutor
from collections import Counter, defaultdict
def build():
    so=H/'libaudit.so'
    s=(E/'bioF7Q3Work'/'work.cpp').read_text(); s0=s
    def sub(a,b,n=None):
        nonlocal s; c=s.count(a); assert c and (n is None or c==n),(a,c); s=s.replace(a,b)
    sub('using namespace std;','using namespace std; static float RN=0,RX=0,DR=0; static int TAG=0; static inline int tg(int a){ return TAG>0?(int)(((unsigned)a*2654435761u>>8)%TAG):a; }',1)
    sub('bool sure(const Word&x){ return x.e>=0&&x.w>=k.say; }','float rn(float w){ return RN>0?max(0.f,w*(1+RN*gauss())):w; } bool sure(const Word&x){ return x.e>=0&&rn(x.w)>=k.say; }',1)
    sub('float hv=k.gain>0?min(1.f,h.second*k.gain)+.001f*h.second:h.second; if(sure(x)&&x.w*hv>top) top=x.w*hv,','float hv=rn(k.gain>0?min(1.f,h.second*k.gain)+.001f*h.second:h.second),xw=rn(x.w); if(sure(x)&&xw*hv>top) top=xw*hv,',1)
    sub('float loud(int a,int g){ float top=0; for(auto&o:own[a]) if(o.s/2==g) top=max(top,o.w);','float loud(int a,int g){ float top=0; for(auto&o:own[a]) if(o.s/2==g) top=max(top,rn(o.w));',1)
    sub('for(auto&o:own[a]) if(o.s==s) m=max(m,o.w);','for(auto&o:own[a]) if(o.s==s) m=max(m,rn(o.w));',1)
    sub('o.w>=(k.tie>0?k.tie*m:m)','rn(o.w)>=(k.tie>0?k.tie*m:m)',1)
    sub('auto*x=match(i,l); float w=x?x->w:0; I+=','auto*x=match(i,l); float w=x?rn(x->w):0; I+=',1)
    sub('put(0,x.e,k.trust*x.w+(e==x.e?v:0))','put(0,x.e,k.trust*rn(x.w)+(e==x.e?v:0))',1)
    sub('void night(){ ph=1;','void relax(float&w){ if(RX>0||DR>0) w=min(1.f,max(0.f,w*(1-DR)*(1+RX*gauss()))); } void night(){ ph=1; if(RX>0||DR>0){ for(auto&O:own) for(auto&o:O) relax(o.w); for(auto&c:q) for(auto&x:c.line) if(x.e>=0) relax(x.w); for(auto&h:hold) for(auto&p:h) relax(p.second); }',1)
    for a,b in (('x->by!=b.a','x->by!=tg(b.a)'),('x->by!=a','x->by!=tg(a)'),('x.by!=a','x.by!=tg(a)'),('x.by=a;','x.by=tg(a);'),('x.no==a','x.no==tg(a)'),('x.no=a;','x.no=tg(a);'),('fresh_<2>(k.up*wv,z),a,z,-1','fresh_<2>(k.up*wv,z),tg(a),z,-1')): sub(a,b)
    s+='\nextern "C" void aud(float a,float b,float c,int t){ RN=a;RX=b;DR=c;TAG=t; }\n'
    (H/'audit.cpp').write_text(s)
    if not so.exists() or so.stat().st_mtime<(H/'audit.cpp').stat().st_mtime-1: subprocess.run(['g++','-O3','-ffp-contract=off','-std=c++17','-shared','-fPIC','-o',str(so),str(H/'audit.cpp')],check=True)
    return so
so=H/'libaudit.so'
if __name__=='__main__': build()
L=C.CDLL(str(so)); L.aud.argtypes=[C.c_float,C.c_float,C.c_float,C.c_int]
for f in ('make','gone','night','step','rd','count','map_','ties'): getattr(L,f).argtypes=getattr(broad.M_,f).argtypes
L.make.restype=C.c_void_p
def circuit(new=True):
    tell.put5(fair=1); a=list(SET['broad']); 
    if new: a[0]=L
    SET['broad']=tuple(a); use('broad')
Q=dict(shake=0,fail=0); IDE=dict(form=1,even=2,whole=1,rho=0,offs=0,spread=0,**Q)
DV={'이상적':IDE,'AlOx':dict(form=1,even=2,whole=1)|broad.dev('AlOx/HfO2',verify=3,**Q),'EpiRAM':dict(form=1,even=2,whole=1)|broad.dev('EpiRAM (SiGe)',verify=3,**Q)}
WORLD={'무리4':{},'무리32':dict(K=32),'무리64':dict(A=2048,K=64),'맥락64':dict(A=256,G=64),'맥락128':dict(A=256,G=128)}
class TimeTable:
    """모든 경험을 때와 함께 두고 물을 때 비교하는 짧은 상대. 앎은 (단서,맥락)마다 흐려지는 셈 하나와 마지막 때."""
    def __init__(s,ep,tau=.25,foe=1.,own=1.,decay=.5,k=20):
        s.n=len(ep); s.tau,s.foe,s.own,s.k=tau,foe,own,k; s.w=defaultdict(Counter); s.t={}
        for i,(a,g,e) in enumerate(ep):
            c=s.w[a,g]
            for x in c: c[x]*=decay
            c[e]+=1; s.t[a,g]=i/s.n
        s.by=defaultdict(dict); s.at=defaultdict(set)
        for (a,g),c in s.w.items(): e,v=c.most_common(1)[0]; s.by[a][g]=(e,math.exp(-(1-s.t[a,g])/tau)); s.at[g].add(a)
        s.memo={}
    def sim(s,a):
        if a in s.memo: return s.memo[a]
        v=defaultdict(float); m=defaultdict(int)
        for g,(e,r) in s.by[a].items():
            for x in s.at[g]:
                if x!=a: f,q=s.by[x][g]; z=e==f; v[x]+=(1 if z else -s.foe)*math.sqrt(r*q); m[x]+=z
        s.memo[a]={x:y for x,y in v.items() if y>0 and m[x]>=2}; return s.memo[a]
    def ask(s,a,g):
        S=s.sim(a); near=sorted((x for x in S if g in s.by[x]),key=lambda x:-S[x]*s.by[x][g][1])[:s.k]; v=Counter()
        for x in near: v[s.by[x][g][0]]+=S[x]*s.by[x][g][1]
        T=sum(v.values()); r=Counter({e:q/T for e,q in v.items()}) if T else Counter()
        for e,q in s.w.get((a,g),{}).items(): r[e]+=s.own*q if q>1 else .8*q      # 한 번뿐이면 이웃의 일치가 이긴다
        return r.most_common(1)[0][0] if r else None
class Table5(Table):
    """저장소의 표 그대로, 옛 경험이 흐려지는 비율만 .7에서 .5로."""
    def __init__(s,ep):
        s.w=defaultdict(Counter)
        for a,g,e in ep:
            c=s.w[a,g]
            for k in c: c[k]*=.5
            c[e]+=1
        s.top={p:max(c,key=c.get) for p,c in s.w.items()}; s.by=defaultdict(dict); s.at=defaultdict(set)
        for (a,g),e in s.top.items(): s.by[a][g]=e; s.at[g,e].add(a)
    def ask(s,a,g): return s.seen(a,g) if (a,g) in s.w else s.new(a,g)
def rival(j):
    s,n,W,kw=j; x=world1(s,**W); m=(TimeTable if n=='때 있는 표' else Table5)([(a,g,e) for a,g,e in x['ep']],**kw)
    r={q:100*st.mean(m.ask(*p)==x['T'][p] for p in P) for q,P in x['kinds'].items() if P}; r['전체 평균']=st.mean(r.values())
    k=len(x['met']); r['색인 비트']=one.index_bits(x['A'],x['G'],k,len({(g,e) for a,g,e in x['ep']}))/k; return r
def cir(j):
    s,k,W,au=j; circuit(); L.aud(*au); return life1((s,k,'one',W))
def tab(j): s,W=j; return life1((s,{},'table',W))
def show(n,R): print(f'{n:34s}',' | '.join(f'{q} {st.mean(r[q] for r in R):.1f}' for q in R[0] if q not in('이름표','최저 전압')),flush=True)
def small(j):
    """PCB에 올릴 만한 크기: 단서 A, 맥락 G, 무리 K, 값 V. 틀림과 예외 없음."""
    s,A,G,K,V,d,frac=j; circuit(); L.aud(0,0,0,0); import mem
    r=random.Random(s*31+5)
    while True:
        rule=[[r.randrange(V) for _ in range(G)] for _ in range(K)]
        if min(sum(x!=y for x,y in zip(rule[p],rule[q])) for p in range(K) for q in range(p))>=G/2: break
    kind=[i%K for i in range(A)]; P=[(a,g) for a in range(A) for g in range(G)]; r.shuffle(P); cut=round(frac*len(P)); T=lambda a,g: rule[kind[a]][g]
    ep=[(a,g,T(a,g)) for a,g in P[:cut] for _ in range(3)]; r.shuffle(ep); m=mem.Mem(A,G,s,**DV[d]); SET['broad']=(L,*SET['broad'][1:]); m.live(ep,8); m.live([],8)
    c=m.m.count(); t=TimeTable(ep); f=lambda ask,Z: 100*st.mean(ask(a,g)==T(a,g) for a,g in Z)
    return f(lambda a,g:m.ask(a,g)[0],P[:cut]),f(lambda a,g:m.ask(a,g)[0],P[cut:]),f(t.ask,P[cut:]),c['켜짐']
if __name__=='__main__':
    S=range(lo,lo+N); ex=ProcessPoolExecutor(os.cpu_count())
    if part=='rivals':
        for w,W in WORLD.items():
            print('==',w); show('저장소의 표',list(ex.map(tab,[(s,W) for s in S])))
            for n in ('표, 흐려짐만 .5로','때 있는 표'): show(n,list(ex.map(rival,[(s,n,W,{}) for s in S])))
            for d in ('이상적','AlOx'): show('회로 '+d,list(ex.map(cir,[(s,DV[d],W,(0,0,0,0)) for s in S])))
    if part in('noise','tag'):
        K=('전체 평균','겪은 것, 규칙','새 조합','바뀐 규칙, 새 조합','비트','켜진 세포')
        C_=[(d,au,n) for d in DV for au,n in (((0,0,0,0),'그대로'),((.03,0,0,0),'읽기 잡음 3%'),((.1,0,0,0),'읽기 잡음 10%'),((.2,0,0,0),'읽기 잡음 20%'),((0,.05,0,0),'쉴 때마다 흔들림 5%'),((0,.15,0,0),'쉴 때마다 흔들림 15%'),((0,0,.03,0),'쉴 때마다 3% 줄어듦'),((0,0,.1,0),'쉴 때마다 10% 줄어듦'))] if part=='noise' else [(d,(0,0,0,t),f'이름표 {t or "온전"}') for d in ('이상적','AlOx') for t in (0,1,2,4,16)]
        R=ex.map(cir,[(s,DV[d],WORLD[w],au) for d,au,n in C_ for w in ('무리4','무리32') for s in S])
        for d,au,n in C_:
            for w in ('무리4','무리32'): r=[next(R) for _ in S]; print(f'{d} | {n} | {w} |',' | '.join(f'{k} {st.mean(x[k] for x in r):.1f}' for k in K),flush=True)
    if part=='small':
        for A,G,K,V in ((8,4,2,2),(8,8,2,2),(16,4,2,2),(16,8,2,2),(16,8,2,4),(16,8,4,4),(32,8,4,4),(64,8,4,4)):
            for d in ('이상적','AlOx'):
                R=list(ex.map(small,[(s,A,G,K,V,d,.6) for s in S])); z=[st.mean(q) for q in zip(*R)]; bad=sum(r[1]<80 for r in R); print(f'단서{A} 맥락{G} 무리{K} 값{V} {d}: 겪은 {z[0]:.1f} 새 {z[1]:.1f} (80 아래 {bad}/{len(R)}) 표 새 {z[2]:.1f} 켜진세포 {z[3]:.1f} | 값마다 소자 하나: 제접점 {A*G*V} 세포말 {z[3]*G*V:.0f} 묶임 {A*z[3]:.0f}',flush=True)
