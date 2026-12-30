"""물음 하나를 회로로 푼다. 아날로그는 ngspice가, 펄스의 때를 재고 다시 내보내는 일은 FPGA 대신 이 파일이 맡는다. 세 판으로 나뉘고 뒤로 돌아가는 길이 없어 차례로 풀어도 같다.
1판 세포: 단서의 묶임 소자로 전류를 받아 차면 펄스  2판 구성원: 세포의 펄스가 묶임 소자를 지나 모임  3판 답의 줄: 접점의 소자에서 온 전하가 모이고 샌다"""
import sys, os, subprocess, tempfile, math; from pathlib import Path
Z_ = Path(__file__).resolve().parent; sys.path.insert(0,str(Z_)); sys.path.insert(0,str(Z_.parent/'bioF7Q3Pulse')); from pulse import *
PCB = dict(tick=100e-6, win=32, tau=64, rate=16, quantum=1, own=1., mark=.5, mem=.06, theta=.0015, vread=.1, ron=13e3, q=35, full=2., swing=3., d2d=.0,      # 회로의 값
    vos=50e-6, gbw=1e6, slew=1e6, ib=1e-12, gain=100., vcmp=2e-3, tol=.01, inj=1e-12, ioff=10e-12, rsw=100., cpar=30e-12, tp=50e-6, clk=20e-9, noise=0.)      # 부품의 흠: 증폭기의 어긋남, 빠르기, 비교기의 어긋남, 저항과 축전기의 오차, 스위치가 흘리는 전하와 전류
OPA = """.subckt opa p n o vos=0
B1 0 x I={IM}*tanh({GM}*(v(p)-v(n)+vos)/{IM})
Rx x 0 {RX}
Cx x 0 {CX}
D1 x hi dc
D2 lo x dc
Vh hi 0 {HI}
Vl lo 0 {LO}
B2 o1 0 V=min(max(v(x),{LO}),{HI})
Ro o1 o 50
.ends
.model dc D(is=1e-14 n=.05)
"""
def opa(p): cx = 1e-11; gm = 2*math.pi*p['gbw']*cx; return OPA.format(IM=p['slew']*cx,GM=gm,RX=1e6/gm,CX=cx,HI=3.3,LO=-3.3)
def run(net, nodes, tstop, step):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d)/'a.cir'; f.write_text('* q3\n'+net+f"\n.options reltol=1e-4 abstol=1e-13 vntol=1e-7 chgtol=1e-15 method=gear klu\n.control\nset wr_singlescale\ntran {step} {tstop} 0 {step} uic\nwrdata {d}/o {' '.join(nodes)}\nquit\n.endc\n.end\n"); r = subprocess.run(['ngspice','-b',str(f)],capture_output=True,text=True,timeout=600); o = Path(d)/'o.data'
        if not o.exists(): o = Path(d)/'o'
        if not o.exists(): raise RuntimeError(r.stdout[-1500:]+r.stderr[-1500:])
        return np.loadtxt(o,ndmin=2)
def rise(t, v, th): i = np.where((v[:-1] < th)&(v[1:] >= th))[0]; return t[i]+(th-v[i])/(v[i+1]-v[i])*(t[i+1]-t[i])
def fall(t, v, th): i = np.where((v[:-1] >= th)&(v[1:] < th))[0]; return t[i]+(th-v[i])/(v[i+1]-v[i])*(t[i+1]-t[i])
def pwl(on, edge=2e-8):      # 켜짐의 목록 [(시작, 길이)] -> 스위치의 문. 겹치면 잇는다
    out = [(0,0)]; end = -1
    for s,w in sorted(on):
        if w <= 0: continue
        if s <= end+2*edge: e = max(end,s+w); out = out[:-2]; end = e; out += [(e,1),(e+edge,0)]; continue
        end = s+w; out += [(s,0),(s+edge,1),(end,1),(end+edge,0)]
    return 'PWL('+' '.join(f'{t:.9g} {v}' for t,v in out)+')'
def filled(p, r, S, tstop, unit, step):
    """차면 펄스를 내고 비우는 칸들. S = [[(전도도, [(켜짐)])]]. unit: 문턱까지 차는 전하. 돌려주는 것: 칸마다 펄스의 때"""
    if len(S) > 2: return [x for i in range(0,len(S),2) for x in filled(p,r,S[i:i+2],tstop,unit,step)]      # 칸끼리 이어지지 않으므로 둘씩 나눠 푼다
    if not S: return []
    n = opa(p)+f"Vr r 0 {-p['vread']}\n"
    for i,In in enumerate(S):
        C = unit/.95*(1+p['tol']*r.normal()); os_ = p['vcmp']*r.normal(); n += f"X{i} 0 n{i} o{i} opa vos={p['vos']*r.normal()}\nC{i} n{i} o{i} {C} ic=0\nCp{i} n{i} 0 {p['cpar']}\nS{i} n{i} o{i} o{i} 0 RS{i}\n.model RS{i} SW(vt={.525+os_/2} vh={.475+os_/2} ron=100 roff=1e12)\nI{i} n{i} 0 {p['ib']}\n"
        for j,(g,on) in enumerate(In): n += f"V{i}_{j} g{i}_{j} 0 {pwl(on)}\nBg{i}_{j} r m{i}_{j} I=v(r,m{i}_{j})*(v(g{i}_{j})/{p['rsw']}+1e-12)\nR{i}_{j} m{i}_{j} n{i} {1/g}\nCi{i}_{j} g{i}_{j} m{i}_{j} {p['inj']}\n"
    d = run(n,[f'v(o{i})' for i in range(len(S))],tstop,step); return [[x for x in rise(d[:,0],d[:,i+1],.99) if x < tstop] for i in range(len(S))]
def lines(p, r, L, tstop, trace=False):
    """답의 줄. L = {답: [(전도도, [(켜짐)])]}. 돌려주는 것: 답마다 켜져 있던 길이(칸)"""
    if not L: return {}
    one = p['vread']/p['ron']*p['win']*p['tick']; C0 = p['full']*one/p['swing']; R0 = p['tau']*p['tick']/C0; vth = p['theta']/p['full']*p['swing']*p['gain']
    n = opa(p)+f"Vr r 0 {-p['vread']}\n"; K = list(L); th = {}
    for i,v in enumerate(K):
        n += f"X{i} 0 n{i} o{i} opa vos={p['vos']*r.normal()}\nC{i} n{i} o{i} {C0*(1+p['tol']*r.normal())} ic=0\nR{i} n{i} o{i} {R0*(1+p['tol']*r.normal())}\nCp{i} n{i} 0 {p['cpar']}\nI{i} n{i} 0 {p['ib']+p['ioff']*r.normal()}\nY{i} o{i} b{i} q{i} opa\nRa{i} b{i} 0 1k\nRb{i} b{i} q{i} {1e3*(p['gain']-1)}\n".replace(f'Y{i} o{i} b{i} q{i} opa',f"Xg{i} o{i} b{i} q{i} opa vos={p['vos']*r.normal()}"); th[v] = vth+p['vcmp']*r.normal()
        for j,(g,on) in enumerate(L[v]): n += f"V{i}_{j} g{i}_{j} 0 {pwl(on)}\nBg{i}_{j} r m{i}_{j} I=v(r,m{i}_{j})*(v(g{i}_{j})/{p['rsw']}+1e-12)\nRm{i}_{j} m{i}_{j} n{i} {1/g}\nCi{i}_{j} g{i}_{j} m{i}_{j} {p['inj']}\n"
    d = run(n,[f'v(o{i}) v(q{i})' for i in range(len(K))],tstop,p['tick']/20); t = d[:,0]; O = {}
    for i,v in enumerate(K): x = d[:,2*i+2]; u,f = rise(t,x,th[v]),fall(t,x,th[v]); O[v] = (sum(f)-sum(u[:len(f)])+(tstop*(len(u)-len(f))-sum(u[len(f):])))/p['tick']
    return (O,d,K,th) if trace else O
def state(m, W):      # 회로가 지닌 묶임을 읽어 둔다
    q = (C.c_int*64)(); f = (C.c_float*64)(); T = [{q[i]:f[i] for i in range(L5.ties(m.m.m,a,q,f))} for a in range(W['A'])]; mem = defaultdict(list); [mem[c].append(a) for a in range(W['A']) for c in T[a]]; return T,mem
def solve(m, S, a, g, seed=0, trace=False, front=None, **k):      # front: 앞의 두 판을 이미 풀었으면 그 펄스의 때
    p = {**PCB,**k}; r = np.random.default_rng([seed,int(a),int(g)]); T,mem = S; chip = lambda *x: 1+p['d2d']*np.random.default_rng([seed,*map(int,x)]).normal() if p['d2d'] else 1; G = lambda w,*x: max(.02,(1/p['q']+(1-1/p['q'])*min(1,w))*chip(*x))/p['ron']; tk = p['tick']; W_ = p['win']*tk; q = lambda t: round(t/p['clk'])*p['clk']; t0 = 5e-6
    full = p['vread']/p['ron']*W_; cells = list(T[a]); fire = front[0] if front else filled(p,r,[[(G(T[a][c],a,c,1),[(t0,W_)])] for c in cells],W_+2*t0,full/p['rate'],tk/20)      # 1판
    who = sorted({b for c in cells for b in mem[c] if b != a}); hit = front[1] if front else filled(p,r,[[(G(T[b][c],b,c,1),[(q(t+1e-6),p['tp']) for t in fire[i]]) for i,c in enumerate(cells) if c in T[b]] for b in who],W_+p['tp']+4*t0,p['vread']/p['ron']*p['tp']*p['quantum'],tk/20)      # 2판
    say = defaultdict(set); [say[b].add((v,round(w,6),round(l,6))) for b,v,w,tie,l in circle(m,a,g)+stood(m,a,g) if b != a]; L = defaultdict(list)
    for wh,v,w,_t,l,*_x in voices(m,a,g):
        if wh < 0: L[v].append((G(w,a,g,v,2),[(t0,q(p['own']*l*W_))]))
    for b,v,w,tie,l in stood(m,a,g):
        if b == a: L[v].append((p['mark']*.7/p['ron'],[(t0,q(l*W_))]))      # 표시: 정해진 저항 하나
    for i,b in enumerate(who):
        for v,w,l in say[b]: L[v].append((G(w,b,g,v,2),[(q(t+1e-6),q(p['mem']*p['quantum']/p['rate']*l*W_)) for t in hit[i]]))
    L = {v:[x for x in X if any(w > 0 for _,w in x[1])] for v,X in L.items()}; L = {v:X for v,X in L.items() if X}; end = W_+p['tp']+p['tau']*tk*(math.log(1.5*p['full']/p['theta'])+.5); o = lines(p,r,L,end,trace); O,x = (o[0],o[1:]) if trace and L else (o,None); y = np.zeros(V)
    for v,l in O.items(): y[v] = l
    return (y,dict(cells=len(cells),fire=fire,who=who,hit=hit,L=L,x=x)) if trace else y
