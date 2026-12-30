"""배우는 회로에서 전류로 하는 일 넷을 ngspice로 푼다. Analog(삶의 시드, 값...)를 고리로 건다."""
import sys, os, subprocess, tempfile, math, time, numpy as np; from pathlib import Path; from collections import defaultdict
PART = dict(tick=100e-6, vread=.1, ron=13e3/.6, q=35*.6, use=.6, vset=.6, vrst=.5, tw=5e-3, tmax=12e-3, rin=1e5, rline=100.,      # 회로의 값. use: 가장 센 말(1)을 소자 대표값(13k옴)의 60%로 둠. tw: 처음부터 끝까지 쓰는 데 걸리는 시간(어림)
    vos=50e-6, gbw=1e6, slew=1e6, vcmp=2e-3, tol=.01, ib=1e-12, ioff=10e-12, d2d=.2, speed=.3, cyc=.2, wild=1, loop=1e-6, blank=1e-5, blind=0)      # 부품과 소자의 흠. wild: 바뀌는 전압이 데이터시트의 폭만큼 소자마다 다름. blind: 멈추는 회로 없이 정해진 시간만 씀
OPA = """.subckt opa p n o vos=0
B1 0 x I={IM}*tanh({GM}*(v(p)-v(n)+vos)/{IM})
Rx x 0 {RX}
Cx x 0 {CX}
D1 x hi dc
D2 lo x dc
Vh hi 0 3.3
Vl lo 0 -3.3
B2 o1 0 V=min(max(v(x),-3.3),3.3)
Ro o1 o 50
.ends
.model dc D(is=1e-14 n=.05)
"""
def opa(p): cx = 1e-11; gm = 2*math.pi*p['gbw']*cx; return OPA.format(IM=p['slew']*cx,GM=gm,RX=1e6/gm,CX=cx)
TMP = tempfile.mkdtemp(prefix='q3'); 
def spice(net, nodes, stop, step):
    f = f'{TMP}/{os.getpid()}'; Path(f+'.cir').write_text('* q3\n'+net+f"\n.options reltol=1e-4 abstol=1e-13 vntol=1e-7 chgtol=1e-15 method=gear\n.control\nset wr_singlescale\ntran {step} {stop} 0 {step} uic\nwrdata {f}.o {' '.join(nodes)}\nquit\n.endc\n.end\n"); r = subprocess.run(['ngspice','-b',f+'.cir'],capture_output=True,text=True,timeout=300); o = Path(f+'.o')
    if not o.exists(): o = Path(f+'.o.data')
    if not o.exists(): raise RuntimeError(r.stdout[-1500:]+r.stderr[-1500:]+net)
    d = np.fromstring(o.read_text(),sep=' ').reshape(-1,1+len(nodes)); o.unlink(); return d
class Analog:
    def __init__(s, seed, math_=False, **k):      # math_: 1 흠 없는 식, 2 소자와 부품의 흠을 식으로 넣은 빠른 모형
        s.p = {**PART,**k}; s.seed,s.ideal = seed,math_; s.r = np.random.default_rng(seed); s.log = defaultdict(list); s.n = defaultdict(int); s.t = defaultdict(float); s.dev = {}
    def part(s, *x): return np.random.default_rng([s.seed,*map(int,x)])      # 부품은 삶 내내 같다
    def G(s, w): p = s.p; return (1/p['q']+(1-1/p['q'])*min(1,max(0,w)))/p['ron']
    def device(s, k):      # 소자마다 다른 것: 끝까지 켰을 때의 세기, 바뀌기 시작하는 전압 둘, 빠르기
        if k not in s.dev: r = s.part(7,*k); p = s.p; s.dev[k] = (max(.4,1+p['d2d']*r.normal())/p['use'],float(np.interp(r.random(),(0,.5,1),(.15,.26,.35))) if p['wild'] else .26,float(np.interp(r.random(),(0,.5,1),(.05,.11,.27))) if p['wild'] else .11,math.exp(p['speed']*r.normal()))
        return s.dev[k]
    def __call__(s, what, n, x, o):
        try: t = time.time(); x = [x[i] for i in range(n)]; y = (s.race if what == 1 else s.ratio if what == 2 else s.write)(what,x); s.n[what] += 1; s.t[what] += time.time()-t; [o.__setitem__(i,float(v)) for i,v in enumerate(y)]
        except Exception as e: import traceback; traceback.print_exc(); os._exit(3)
    # 1. 경주: 켜진 줄마다 전압(1-흔한 정도)을 걸고, 세포마다 제 말의 소자로 들어온 전류를 적분한다. 먼저 1V에 닿는 세포가 답한다
    def race(s, _w, x):
        dt,m = x[0],int(x[1]); C = []; i = 2
        for _ in range(m): c,v,n = int(x[i]),x[i+1],int(x[i+2]); C.append((c,v,[(x[i+3+2*j],x[i+4+2*j]) for j in range(n)])); i += 3+2*n
        p = s.p; V = [v for _,v,_ in C]; I = [sum(y*(w if w >= 0 else 1/16) for w,y in L) for *_,L in C]; T = [(1-v)/J if J > 0 else 1e9 for v,J in zip(V,I)]; z = int(np.argmin(T)) if T else -1; best = (z,T[z]) if m and T[z] <= dt else (-1,dt)
        if s.ideal == 2:
            z = [s.part(1,c).normal(size=3) for c,*_ in C]; J_ = [sum(y*(s.G(w)*s.p['ron'] if w >= 0 else 1/16) for w,y in L)/(1+s.p['tol']*q[2]) for (*_,L),q in zip(C,z)]; T = [max(0,1+s.p['vcmp']*q[1]-v)/J if J > 0 else 1e9 for v,J,q in zip(V,J_,z)]; j = int(np.argmin(T)) if T else -1; best = (j,T[j]) if m and T[j] <= dt else (-1,dt); return (*best,*[v+J*best[1] for v,J in zip(V,J_)])
        if s.ideal or not any(I) or dt < 1e-3: return (*best,*[v+J*best[1] for v,J in zip(V,I)])
        unit = p['vread']/p['ron']*p['tick']; net = opa(p); K = [j for j in range(m) if I[j] > 0]; th = {}
        for j in K:
            r = s.part(1,C[j][0]); a,b,c = r.normal(size=3); th[j] = 1+p['vcmp']*b; net += f"X{j} 0 n{j} o{j} opa vos={p['vos']*a}\nC{j} n{j} o{j} {unit*(1+p['tol']*c)} ic={-V[j]}\nI{j} n{j} 0 {p['ib']+p['ioff']}\n"
            for l,(w,y) in enumerate(C[j][2]): net += f"V{j}_{l} d{j}_{l} 0 {-y*p['vread']}\nRl{j}_{l} d{j}_{l} e{j}_{l} {p['rline']}\nR{j}_{l} e{j}_{l} n{j} {1/s.G(w) if w >= 0 else 16*p['ron']}\n"
        stop = dt*p['tick']; d = spice(net,[f'v(o{j})' for j in K],stop,min(stop/4,5e-6)); t = d[:,0]; best = (-1,dt); 
        for a,j in enumerate(K):
            v = d[:,a+1]; h = np.where(v >= th[j])[0]
            if len(h): q = h[0]; tt = (t[q] if q == 0 else t[q-1]+(th[j]-v[q-1])/(v[q]-v[q-1])*(t[q]-t[q-1]))/p['tick']; best = (j,tt) if tt <= best[1] else best
        s.log['경주'].append((z if T and T[z] <= dt else -1,best[0],T[z] if T and T[z] <= dt else dt,best[1])); return (*best,*[float(np.interp(best[1]*p['tick'],t,d[:,K.index(j)+1])) if j in K else V[j] for j in range(m)])
    # 2. 비율: 맞은 줄은 +1V로, 틀린 줄은 -1V로 저항을 하나씩 물리면 만나는 점이 (맞음-틀림)/(모두)다. 깎는 몫은 저항의 비로 정해지는 증폭기 하나
    def ratio(s, _w, x):
        now,miss,L = x[0],x[1],x[2:]; P = sum(v for v in L if v > 0); N = -sum(v for v in L if v < 0); ideal = (min(1,now/max(1,miss)),(P-N)/max(1e-6,P+N))
        if s.ideal: return ideal
        p = s.p; r = s.part(2); R = lambda: p['rin']*(1+p['tol']*r.normal()); net = opa(p)+"Vp vp 0 1\nVn vn 0 -1\n"; net += ''.join(f"Rj{i} {'vp' if v > 0 else 'vn'} j {R()/max(1e-3,abs(v))}\n" for i,v in enumerate(L))+f"Rz j 0 1e9\nXj j jo jo opa vos={p['vos']*r.normal()}\n"
        net += ''.join(f"Ra{i} vn a {R()}\n" for i in range(max(1,int(now))))+''.join(f"Rb{i} a so {R()}\n" for i in range(max(1,int(miss))))+f"Xs 0 a so opa vos={p['vos']*r.normal()}\nCs a so 1e-11\n"
        d = spice(net,['v(jo)','v(so)'],1e-4,1e-5); y = (min(1,d[-1,2]) if now > 0 else 0,d[-1,1]); s.log['비율'].append((*ideal,*y)); return y
    # 3, 4. 쓰기: 0.1V로 읽은 전류를 축전기에 붙잡고, 거기서 정한 만큼 달라질 때까지 센 전압을 건다. 닿으면 제 비교기가 끈다
    def write(s, what, x):
        w,d = x[0],x[1]; goal = min(1,max(0,w+d)); 
        if s.ideal == 1: return (goal,)
        if s.ideal == 2: top = s.device((what,x[2],x[3] if what == 3 else x[4]))[0]; q = 1/s.p['q']; y = goal+(.001 if d > 0 else -.003 if s.p['blind'] else .003)+.003*s.r.normal() if goal > 0 else 0; return (min(1,max(0,min(y,(top-q)/(1-q)))),)
        p = s.p; key = (what,x[2],x[3] if what == 3 else x[4]); top,vf,vr,sp = s.device(key); a,b = s.r.normal(size=2); up = d > 0; vw = p['vset'] if up else p['vrst']; Rf = 2.4*p['ron']/vw; k = vw/p['vread']; span = 1-1/p['q']; x0 = min(1,max(0,w*span/(top-1/p['q']))); rate = sp*math.exp(p['cyc']*s.r.normal())/p['tw']
        g = f"({1/p['ron']}*({1/p['q']}+{top-1/p['q']}*v(x)))"; step = abs(d)*span*vw/p['ron']*Rf*(1+p['tol']*a); most = vw/p['ron']*Rf; t0 = 1e-4;      # 읽기는 정방향, 지우기는 역방향
        reach = f"-v(o)-min(v(h)+{step},{most})" if up else f"v(h)-{step}-v(o)"; stop = f"time>{t0+abs(d)*p['tw']}" if p['blind'] else f"{reach}+({p['vcmp']*s.r.normal()})>0"
        net = opa(p)+f"Bd d 0 V=time<{t0*.9} ? {p['vread']} : (time>{t0} ? {vw if up else -vw}*(v(tr)<.5 ? 1 : 0) : 0)\nBm d n I=v(d,n)*{g}\nCx x 0 1 ic={x0}\nBx 0 x I={rate}*(v(d,n)>{vf} ? (v(d,n)-{vf})/{p['vset']-.26}*(v(x)<1 ? 1 : 0) : (v(d,n)<{-vr} ? (v(d,n)+{vr})/{p['vrst']-.11}*(v(x)>0 ? 1 : 0) : 0))\n"
        net += f"X1 0 n o opa vos={p['vos']*b}\nRf n o {Rf}\nCf n o 1e-11\nBh 0 h I=time<{t0*.8} ? (-{k}*v(o)-v(h))/1e4 : -{p['ioff']}\nCh h 0 1e-9 ic=0\nBt 0 tr I=time>{t0+p['blank']} ? ({stop} ? 1e-3 : 0) : 0\nCt tr 0 {2e-3*p['loop']} ic=0\nRt tr 0 1e9\nDt tr tc dc\nVt tc 0 1.2\n"
        q = spice(net,['v(x)','v(tr)'],t0+p['tmax'],2e-5); e = q[-1,1]; y = min(1,max(0,e*(top-1/p['q'])/span)); s.log['쓰기'].append((what,w,d,goal,y,q[-1,2] > .5)); return (y,)
