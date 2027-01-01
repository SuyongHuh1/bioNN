"""Q3-Join 새 규칙의 회로. ../spice2/real.py에서 세 곳만 바꾸었다.
1. 옅어짐: 접점 자신에 0.3V를 거는 시간을 세포의 전압이 정한다(빠른 경사 전압과 세포마다 비교기 하나). 모두에게 거는 것은 0.06us뿐이다. 단서 쪽은 따로 0.6us.
2. 확신하고 틀림: 틀린 만큼의 전압에 흔적의 비 절반을 더해 0 아래이면 그 답을 절반 넘게 믿은 것이다. 비교기 하나와 느린 경사 전압이 얼마나 넘었는지를 시간으로, 시계가 펄스 수로 바꾼다.
3. 줄 지우기: 그 펄스 수만큼 그 답의 줄의 접점 모두(P와 M)에 지우는 펄스를 건다."""
import sys; from pathlib import Path; H_=Path(__file__).resolve().parent; sys.path[:0]=[str(H_.parent/'spice')]
import whole; from whole import *
LIB=OPA+""".model nm NMOS(level=1 vto=.7 kp=1e-4 lambda=.02)
.model pm PMOS(level=1 vto=-.7 kp=4e-5 lambda=.02)
.global vp vm vq vh nb pb mb
.subckt cmp ip im o vos=0
Vo q ip {vos}
M1 a im t vm nm W=20u L=1u
M2 b q t vm nm W=20u L=1u
M3 a a vp vp pm W=10u L=1u
M4 b a vp vp pm W=10u L=1u
Mt t mb vm vm nm W=10u L=1u
M5 o b vp vp pm W=20u L=1u
M6 o mb vm vm nm W=10u L=1u
Cb b 0 5e-14
Co o 0 5e-14
.ends
.subckt ota ip im o en RE=1.4meg vos=0
Vo q ip {vos}
Q1 a q t n
Q2 o im t n
Q3 a a vh p
Q4 o a vh p
Q5 w nb f n
Rf f vm {RE}
S1 w t en 0 sw
Bi nen 0 V=1-v(en)
S2 w 0 nen 0 sw
Ct t 0 1e-15
.ends
"""
whole.OPA=LIB
BIAS="""Vp vp 0 5
Vm vm 0 -5
Vq vq 0 -3.5
Vh vh 0 1.5
Rnb vp nr 868k
Qbiasn1 nr nb vm n
Qbiasn2 vp nr nb n
Rpr pr vm 850k
Qbiasp1 pr pb pe p
Rbiasp vp pe 2e4
Qbiasp2 vm pr pb p
Rmb vp mb 415k
Mmb mb mb vm vm nm W=10u L=1u
"""
KR=dict(hum=0.,vcmp=2e-3,vota=.5e-3,gain=.1,vdec=.3,wd=.3,ud=.1,co=.03,all=.01,wipe=.5,sure=.5)
TP=1e-6; LEAD=2.8e-7      # 지우는 펄스 하나, 비교기의 늦음만큼 먼저 출발시키는 시간
hi=lambda n: f"(0.5*(1+tanh(v({n})*2)))"
def run(net,nodes,stop,step):      # 증폭기와 배열을 푸는 큰 회로는 오차 한계를 넉넉히(축전기에 모인 양의 차이 0.03펄스 안)
    f=f'{TMP}/r{os.getpid()}'; Path(f+'.cir').write_text('* q3-join\n'+LIB+net+f"\n.options klu reltol=1e-3 abstol=1e-12 vntol=1e-6 chgtol=1e-16 method=gear itl4=100 itl1=500\n.control\nset wr_singlescale\ntran {step} {stop} 0 {step} uic\nwrdata {f}.o {' '.join(nodes)}\nquit\n.endc\n.end\n"); r=subprocess.run(['ngspice','-b',f+'.cir'],capture_output=True,text=True,timeout=600); o=Path(f+'.o')
    if not o.exists(): o=Path(f+'.o.data')
    if not o.exists(): raise RuntimeError(r.stdout[-1500:]+r.stderr[-1500:])
    d=np.fromstring(o.read_text(),sep=' ').reshape(-1,1+len(nodes)); o.unlink()
    if d[-1,0]<.999*stop: raise RuntimeError('stopped early '+r.stdout[-800:]+r.stderr[-800:])
    return d
class Real(Whole):
    def __init__(s,A,G,D,seed,**k):
        super().__init__(A,G,D,seed,**{**KR,**k}); r=np.random.default_rng([seed,77]); s.vc=s.k['vcmp']*r.standard_normal(80); s.vo=s.k['vota']*r.standard_normal(80); s.re=np.maximum(.5,1+s.k['gain']*r.standard_normal(80)); s.seen=np.zeros((A,G),bool); s.sw=np.maximum(.2,1+s.d['d2d']*r.standard_normal(s.w.shape)); s.wiped=[]      # 부품마다의 어긋남은 한 벌에서 내내 같다
    def pass_(s,a,g,y=None,learn=True,th=.1):
        k,d,D=s.k,s.d,s.D; R0=d['Ron']; os_=iter(s.os); vc=iter(s.vc); C=[0]
        amp=lambda n,p,m,o: f"Vo{n} {n}p {p} {next(os_):.3g}\nX{n} {n}p {m} {o} opa\n"
        def cmp(p,n,o): C[0]+=1; return f"Xc{C[0]} {p} {n} {o} cmp vos={next(vc):.3g}\n"
        net=BIAS+f"Vr row 0 {VR}\nVn rn 0 {-VR}\nRl row r1 {d['Rline']}\nVth th 0 {th*VR}\n"; gu=s.cond(s.u[a],s.ou[a]); gw=s.cond(s.w[:,g],s.ow[:,g]); gc=s.cond(s.c[a,g],s.oc[a,g])
        for i in range(D): net+=f"Ru{i} r1 c{i} {1/gu[i]:.6g}\nRk{i} rn c{i} {R0/d['off']:.6g}\nRf{i} c{i} o{i} {R0*.05*k['U']/VR:.6g}\nCf{i} c{i} o{i} 2e-13\n"+amp(f'c{i}_','0',f'c{i}',f'o{i}')+f"Ra{i} o{i} j{i} 1e5\nRb{i} j{i} i{i} 1e5\nCi{i} j{i} i{i} 1e-12\n"+amp(f'j{i}_','0',f'j{i}',f'i{i}')
        for v in range(V):
            for i in range(D): net+=f"RP{v}_{i} o{i} s{v} {1/gw[0,v,i]:.6g}\nRM{v}_{i} i{i} s{v} {1/gw[1,v,i]:.6g}\n"
            net+=f"Rx{v} s{v} x{v} {R0*UT*k['R']/.05:.6g}\nCx{v} s{v} x{v} 2e-13\n"+amp(f's{v}_','0',f's{v}',f'x{v}')+f"Vb{v} b{v} x{v} {UT*(s.bi[v]+k['slip']*s.r.standard_normal()):.6g}\n"
            net+=f"Rc{v} rn k{v} {1/gc[v]:.6g}\nRq{v} row k{v} {R0/d['off']:.6g}\nRh{v} k{v} kn{v} {R0:.6g}\nCh{v} k{v} kn{v} 2e-13\n"+amp(f'k{v}_','0',f'k{v}',f'kn{v}')+cmp(f'kn{v}','th',f'pr{v}')
        P=[(i,j) for i in range(V) for j in range(i+1,V)]; net+=''.join(cmp(f'b{i}',f'b{j}',f'cb{i}{j}')+cmp(f'kn{i}',f'kn{j}',f'ck{i}{j}') for i,j in P)      # 둘씩 견주는 비교기 여섯과 논리로 가장 큰 것을 고른다
        win=lambda c,v: '*'.join(hi(f'{c}{v}{j}') if v<j else f"(1-{hi(f'{c}{j}{v}')})" for j in range(V) if j!=v)
        net+=f"Bem em 0 V=1-{'*'.join(f'(1-{hi(f'pr{v}')})' for v in range(V))}\n"+''.join(f"Bw{v} ww{v} 0 V={win('cb',v)}\nBk{v} kw{v} 0 V={win('ck',v)}\n" for v in range(V))
        net+=''.join(f"Vy{v} y{v} 0 {int(v==y)}\n" if y is not None else f"By{v} y{v} 0 V=v(em)*v(kw{v})+(1-v(em))*v(ww{v})\n" for v in range(V)); L4=lambda n: [f'v({n}{v})' for v in range(V)]
        nodes=L4('x')+L4('b')+L4('kn')+L4('y')
        if not learn:      # 답하기와 비우기: 접점의 답이 다른 답보다 1.2(31mV) 넘게 앞서는지
            s.n['read']+=1
            for v in range(V): net+=f"Rs{v} b{v} bs{v} {k['free']*UT/IB:.6g}\nQl{v} bs{v} nb vm n\n"+''.join(cmp(f'bs{v}',f'b{j}',f'cl{v}{j}') for j in range(V) if j!=v)
            net+=f"Ble lea 0 V={'+'.join(f'v(kw{v})*'+'*'.join(hi(f'cl{v}{j}') for j in range(V) if j!=v) for v in range(V))}\n"
            q=run(net,nodes+L4('pr')+L4('ww')+L4('kw')+['v(lea)','v(em)'],3e-5,2e-6)[-1,1:]; q_=q[4*V:]; return dict(x=q[:V]/UT,b=q[V:2*V]/UT,c=q[2*V:3*V]/VR,y=q[3*V:4*V],pr=q_[:V]>0,said=int(q_[V:2*V].argmax()),own=int(q_[2*V:3*V].argmax()),lead=q_[3*V]>.5,em=q_[3*V+1]>.5)
        s.n['learn']+=1; net+=''.join(f"Ct{b} t{b} 0 1e-10 ic={max(1e-4,s.tr[b,g]):.6g}\n"+amp(f't{b}_',f't{b}','mx',f'td{b}')+f"Dt{b} td{b} mx dc\n" for b in range(s.A))+"Rmx mx vm 1e6\n"
        vi=lambda n,i,o: f"Q{n}a {n}c {n}b {n}e n\nR{n} {n}e 0 1e5\n"+amp(f'{n}_',i,f'{n}e',f'{n}b')+f"C{n} {n}b {n}e 1e-12\nQ{n}p {n}c {n}c {n}f p\nR{n}f vp {n}f 2e4\nQ{n}q {o} {n}c {n}g p\nR{n}g vp {n}g 2e4\n"      # 전압을 전류로: 증폭기, 트랜지스터, 저항
        net+=vi('ia',f't{a}','n1')+vi('ib','mx','n4')+"Qm1 n4 n4 vm n\nQm2 n2 n4 vm n\nQm3 n2 nb vm n\nQm4 n3 pb pf p\nRm4 vp pf 2e4\nQt1 n1 n1 vq n\nQt2 vp n1 n2 n\nQt3 n3 n3 n2 n\nQ4 e n3 vq n\nQg ge n3 vq n\nQz zq n3 vq n\n"      # 바이폴라 넷의 고리: 10uA x 흔적 / 가장 새 흔적
        net+=f"Rge ge 0 {k['gate']*VR/IB}\nRzq zq zp {k['vdec']/IB}\nCzq zq zp 1e-12\n"+amp('zq_','0','zq','zp')+"Rzr zp zr 1e5\nRzs zr zm 1e5\nCzs zr zm 1e-12\n"+amp('zr_','0','zr','zm')
        for v in range(V): net+=f"Qs{v} cc{v} b{v} e n\nQp{v} cc{v} cc{v} vp p\nQq{v} er{v} cc{v} vp p {s.g0[v]:.5f}\nQy{v} yy{v} n3 vq n {s.g1[v]:.5f}\nSa{v} yy{v} er{v} y{v} 0 sw\nBz{v} yn{v} 0 V=1-v(y{v})\nSb{v} yy{v} 0 yn{v} 0 sw\nRe{v} er{v} ve{v} {VR/IB}\nCe{v} er{v} ve{v} 1e-11\n"+amp(f'e{v}_','0',f'er{v}',f've{v}')+f"Sg{v} ve{v} gy y{v} 0 sw\nRd{v} ve{v} va{v} 3000\nRe_{v} va{v} 0 1000\n"
        t0=4e-5; t1=t0+T; t2=t1+2e-6; tt=lambda x: k['lr']*d['lev']*x*UNIT*CQ*R0/k['vdec']; tg,ta,tu=1.25*tt(k['wd']*k['U']),tt(k['all']),tt(k['ud']); t3=t2+tg+2e-6; NP=int(round(k['wipe']*(1-k['sure'])*d['lev'])); tw=NP*TP; t4=t3+tw+1.5e-6
        net+=f"Rgy gy 0 1e6\nRg1 gy gs 1e5\nRg2 ge gs 1e5\n"+cmp('gs','0','gc')+f"Vwin win 0 PWL(0 0 {t0} 0 {t0+1e-7:.8g} 1 {t1} 1 {t1+1e-7:.8g} 0)\nVd dec 0 PWL(0 0 {t2} 0 {t2+1e-9:.10g} 1 {t2+tg:.10g} 1 {t2+tg+1e-9:.10g} 0)\nVda da 0 PWL(0 0 {t2} 0 {t2+1e-9:.10g} 1 {t2+ta:.10g} 1 {t2+ta+1e-9:.10g} 0)\nVdu du_ 0 PWL(0 0 {t2} 0 {t2+1e-9:.10g} 1 {t2+tu:.10g} 1 {t2+tu+1e-9:.10g} 0)\nVwx wx 0 PWL(0 0 {t3} 0 {t3+1e-8:.10g} 1 {t4:.10g} 1 {t4+1e-8:.10g} 0)\nBwg wg 0 V=v(win)*{hi('gc')}\nBdu dgu 0 V=v(du_)*{hi('gc')}\nBwn wn 0 V=1-v(win)\nQra ra pb ph p\nRrp vp ph 2e4\nCra ra 0 {IB*T/(.05*k['U']):.6g}\nSra ra 0 wn 0 sw\n"+amp('ra_','ra','rb','rb')
        net+=f"Vrm rm 0 PWL(0 1 {t2-LEAD:.10g} 1 {t2-LEAD+1e-9:.10g} 0 {t2+tg:.10g} 0 {t2+tg+1e-9:.10g} 1)\nBrn rn2 0 V=v(rm)\nQrc rc pb ph2 p\nRrq vp ph2 2e4\nCrc rc 0 {IB*tg/(.05*k['U']):.6g}\nSrc rc 0 rn2 0 sw\nBxn xn 0 V=1-v(wx)\nQrx rx pb ph3 p\nRrx vp ph3 2e4\nCrx rx 0 {IB*tw/((1-k['sure'])*VR):.6g}\nSrx rx 0 xn 0 sw\n"+amp('rx_','rx','ry','ry')+f"Vck ck 0 PULSE(0 1 {t3+1.4*TP:.8g} 1e-8 1e-8 {.3*TP:.6g} {TP:.6g})\n"
        for v in range(V): net+=f"Rwa{v} ve{v} wp{v} 1e5\nRwb{v} zp wp{v} {1e5*k['vdec']/(k['sure']*VR):.6g}\nRwc{v} ry wp{v} 1e5\n"+cmp('0',f'wp{v}',f'wo{v}')+f"Cn{v} cnt{v} 0 1e-12 ic=0\nBn{v} 0 cnt{v} I=v(ck)*v(wx)*(1-v(y{v}))*{hi('gc')}*{hi(f'wo{v}')}*{1e-12/(.31*TP):.6g}\n"      # 확신하고 틀린 만큼의 펄스 수
        n_=0
        for i in range(D):
            for m,q_ in ((0,'P'),(1,'M')): net+=''.join(f"R{q_}b{v}_{i} ve{v} {q_}n{i} {1/gw[m,v,i]:.6g}\n" for v in range(V))+f"R{q_}r{i} {q_}n{i} {q_}o{i} {R0*k['R']:.6g}\nC{q_}r{i} {q_}n{i} {q_}o{i} 2e-13\n"+amp(f'{q_}{i}_','0',f'{q_}n{i}',f'{q_}o{i}')+f"R{q_}u{i} {q_}o{i} {q_}a{i} 5000\nR{q_}w{i} {q_}a{i} 0 1000\n"
            net+=cmp(f'i{i}','rb',f'cp{i}')+f"Bon{i} on{i} 0 V=v(wg)*{hi(f'cp{i}')}\n"+cmp(f'i{i}','rc',f'cd{i}')+f"Bdg{i} dg{i} 0 V={hi('gc')}*(1-(1-v(da))*(1-v(dec)*{hi(f'cd{i}')}))\n"
            RE=lambda I: UT*math.log(IB/I)/I*s.re[n_]
            Iw=k['lr']*d['lev']/k['R']*k['U']*UNIT*CQ/T/(VR/4/2/UT); Iu=k['lr']*d['lev']/k['U']*UNIT*CQ/T/(VR/6/2/UT)
            for v in range(V): net+=f"Cw{v}_{i} qw{v}_{i} 0 {CQ} ic={s.qw[g,v,i]*UNIT:.6g}\nXw{v}_{i} va{v} 0 qw{v}_{i} on{i} ota RE={RE(Iw):.6g} vos={s.vo[n_]:.3g}\nRdP{v}_{i} zm dP{v}_{i} {1/gw[0,v,i]:.6g}\nRdM{v}_{i} zp dP{v}_{i} {1/gw[1,v,i]:.6g}\nSd{v}_{i} dP{v}_{i} qw{v}_{i} dg{i} 0 sw\n"; n_+=1
            net+=f"Cu{i} qu{i} 0 {CQ} ic={s.qu[a,i]*UNIT:.6g}\nXu{i} Ma{i} Pa{i} qu{i} wg ota RE={RE(Iu):.6g} vos={s.vo[n_]:.3g}\nRdu{i} zm du{i} {1/gu[i]:.6g}\nRdc{i} zm du{i} {R0*k['ud']*k['U']/k['co']:.6g}\nSdu{i} du{i} qu{i} dgu 0 sw\n"; n_+=1
        q=run(net,nodes+L4('ve')+['v(zp)','v(wn)']+[f'v(qw{v}_{i})' for v in range(V) for i in range(D)]+[f'v(qu{i})' for i in range(D)]+['v(gc)']+L4('cnt'),t4+1e-6,2e-6)[-1,1:]; cnt=q[-V:]; q=q[:-V]; p=4*V; s.qw[g]=q[p+V+2:p+V+2+V*D].reshape(V,D)/UNIT; s.qu[a]=q[-D-1:-1]/UNIT
        o=dict(x=q[:V]/UT,b=q[V:2*V]/UT,c=q[2*V:3*V]/VR,y=q[3*V:4*V],e=q[p:p+V]/VR,z=q[p+V]/k['vdec'],gate=float(q[-1]>0),wipe=[int(round(c)) for c in cnt]); s.log.append(o); s.fire('pool',[('w',g,v,i) for v in range(V) for i in range(D)]+[('u',a,i) for i in range(D)]); s.erase(g,o['wipe']); return o
    def erase(s,g,N):      # 줄 지우기: 읽어 보지 않고 정한 수의 펄스만 건다
        d=s.d; L=[(m,g,v,i) for v in range(V) if N[v]>0 for m in (0,1) for i in range(s.D) if s.w[m,g,v,i]>0]
        if not L: return
        a=d['nd']; c=1-math.exp(-a); net=''.join(f"Cs{j} s{j} 0 1e-9 ic={s.w[l]:.6g}\nVw{j} w{j} 0 PWL(0 0 1e-7 0 1.1e-7 1 {1e-7+N[l[2]]*TP:.8g} 1 {1.1e-7+N[l[2]]*TP:.8g} 0)\nBs{j} 0 s{j} I=-v(w{j})*{1e-9*a/c/d['lev']*s.sw[l]/TP:.6g}*(1-{c:.6g}*(1-v(s{j})))*tanh(max(0,v(s{j}))*300)\n" for j,l in enumerate(L)); q=run(net,[f'v(s{j})' for j in range(len(L))],max(N)*TP+3e-7,5e-8)[-1,1:]; s.wiped.append((g,N))
        for l,x in zip(L,q): s.w[l]=min(1,max(0,x+d['c2c']*N[l[2]]**.5*s.r.standard_normal()))
    def fire(s,how,L):
        k,d=s.k,s.d; P=[]
        for l in L:
            q=(s.qw if l[0]=='w' else s.qu)[l[1:]]; h=k['pool'] if how=='pool' else max(k['flush'],s.r.random())
            if abs(q)>=h*.9: P.append((l,q,h))      # 멀리 못 미치는 것은 회로에 올리지 않는다(결과는 같다)
        if P:
            n=1 if how=='rest' else int(max(abs(q) for _,q,_ in P))+1; per=2e-6; pw=lambda a,b: 'PULSE(0 1 {} 1e-8 1e-8 {} {})'.format(a,b-a-1e-8,per); net=BIAS+f"Rub vp ur 9.46meg\nQua ur ub vm n\nQub vp ur ub n\nQuc uq ub vm n\nQud uq up vp p\nQue vm uq up p\nVd de 0 {pw(1e-7,4e-7)}\nVc co 0 {pw(5e-7,8e-7)}\nVw wr 0 {pw(9e-7,1.9e-6)}\n"; nodes=[]; J=[]
            for j,(l,q,h) in enumerate(P):
                up=q>0; sg=1 if up else -1; vo=k['vcmp']*s.r.standard_normal()
                if l[0]=='w': m=(1,0)[int(not up)]; dev=(m,)+l[1:] if s.w[(m,)+l[1:]]>.5/d['lev'] else (1-m,)+l[1:]; grow=dev[0]==(0 if up else 1); x0=s.w[dev]
                else: dev=l[1:]; grow=up; x0=s.u[dev]
                a=d['nu'] if grow else d['nd']; c=1-math.exp(-a); J.append((l,dev)); err=math.hypot(d['c2c'],d['offs'])*s.r.standard_normal(); pn=(f'q{j}',f'r{j}') if up else (f'r{j}',f'q{j}')
                net+=f"Cq{j} q{j} 0 {CQ} ic={q*UNIT:.6g}\nBr{j} r{j} 0 V={sg}*(v(h{j})>.5 ? {min(h,1)*UNIT:.6g} : {h*UNIT:.6g})\nXa{j} {pn[0]} {pn[1]} d{j} cmp vos={vo:.3g}\nCh{j} h{j} 0 1e-12 ic=0\nBh{j} 0 h{j} I=v(de)*2e-5*({hi(f'd{j}')}-v(h{j}))\nCn{j} n{j} 0 1e-12 ic=0\nBn{j} 0 n{j} I=v(co)*(v(h{j})>.5 ? 1 : 0)*{1e-12/2.9e-7:.6g}\nBg{j} g{j} 0 V=v(wr)*(v(h{j})>.5 ? 1 : 0)\nBf{j} f{j} 0 V=1-v(g{j})\n{f'Qk{j} k{j} ub vm n' if up else f'Qk{j} k{j} up vp p'}\nSk{j} k{j} q{j} g{j} 0 sw\nSl{j} k{j} 0 f{j} 0 sw\nCs{j} s{j} 0 1e-9 ic={x0:.6g}\n"      # 문턱 비교기, 센 펄스 수, 1uA로 한 펄스 덜어 내기, 소자의 상태
                sat=f"tanh(max(0,{f'1-v(s{j})' if grow else f'v(s{j})'})*300)"; I=(1 if grow else -1)*1e-9
                if l[0]=='w': xp=(f'z{j}',f's{j}') if grow else (f's{j}',f'z{j}'); net+=f"Bz{j} z{j} 0 V={x0:.6g}{'+' if grow else '-'}(v(n{j})/{d['lev']}{err-.2/d['lev']:+.6g}*(v(n{j})>.5 ? 1 : 0))\nXb{j} {xp[0]} {xp[1]} m{j} cmp\nBs{j} 0 s{j} I=v(g{j})*{I*2.5/d['lev']/1e-6:.6g}*{hi(f'm{j}')}*{sat}\n"      # 읽어 보며 비교기가 끊는다
                else: net+=f"Bs{j} 0 s{j} I=v(g{j})*{I*a/c/d['lev']*s.su[dev]/.99e-6:.6g}*(1-{c:.6g}*v(s{j}))*{sat}\n"
                nodes+=[f'v(q{j})',f'v(s{j})',f'v(n{j})']
            q=run(net,nodes,n*per,2e-8)[-1,1:].reshape(-1,3); s.n['write']+=1
            for (l,dev),(qq,x,cnt) in zip(J,q):
                p=round(cnt); s.pulses+=p; X=s.w if l[0]=='w' else s.u; X[dev]=min(1,max(0,x+(d['c2c']*p**.5*s.r.standard_normal() if l[0]=='u' else 0))); (s.qw if l[0]=='w' else s.qu)[l[1:]]=qq/UNIT
        if how=='rest': s.qw[:]=0; s.qu[:]=0
    def own(s,L):
        d=s.d; net=BIAS+'Vw wr 0 PWL(0 0 1e-6 0 1.01e-6 1 2.8e-5 1 2.81e-5 0)\n'
        for j,(i,amt) in enumerate(L):
            grow=amt>0; n=abs(amt)*d['lev']; p=int(n)+(s.r.random()<n%1); a=d['nu'] if grow else d['nd']; c=1-math.exp(-a); x0=s.c[i]; s.pulses+=min(p,40); goal=-1 if amt==-9 else x0+(1 if grow else -1)*(p/d['lev']+math.hypot(d['c2c'],d['offs'])*s.r.standard_normal()*(p>0)); xp=(f'z{j}',f's{j}') if grow else (f's{j}',f'z{j}')
            net+=f"Cs{j} s{j} 0 1e-9 ic={x0:.6g}\nVz{j} z{j} 0 {goal:.6g}\nXb{j} {xp[0]} {xp[1]} m{j} cmp\nBs{j} 0 s{j} I=v(wr)*{(1 if grow else -1)*1e-9*a/c/d['lev']*2/.5e-6:.6g}*(1-{c:.6g}*v(s{j}))*{hi(f'm{j}')}*tanh(max(0,{f'1-v(s{j})' if grow else f'v(s{j})'})*300)\n"
        q=run(net,[f'v(s{j})' for j in range(len(L))],2.9e-5,5e-8)[-1,1:]; s.n['write']+=1
        for (i,amt),x in zip(L,q): s.c[i]=min(1,max(0,x))
    def event(s,a,g,y):      # 접점이 남았는지, 세포가 무어라 하는지는 모두 비교기의 출력으로 정한다
        s.tr[a,g]=1; s.pass_(a,g,y); o=s.pass_(a,g,learn=False)
        if s.seen[a,g] and not o['em']:
            if o['said']!=y: s.own([((a,g,y),s.k['grain'])])
        else: s.own([((a,g,y),s.k['grain'])]+[((a,g,v),-s.k['down']) for v in range(V) if v!=y and o['pr'][v]])
        s.seen[a,g]=True
    def rest(s,release=True):
        R=[tuple(x) for x in np.argwhere(s.seen)]; gone=[]
        for i in s.r.permutation(len(R)): s.pass_(*R[i])
        for a,g in R:
            if s.c[a,g].max()<=0: continue      # 이미 끝까지 비운 접점은 읽지 않아도 답이 같다
            o=s.pass_(a,g,learn=False)
            if release and o['em'] and o['lead']: gone+=[((a,g,v),-9) for v in range(V) if s.c[a,g,v]>0]
        if gone: s.own(gone)
        Tn=1e-3; net=''.join(f"Ct{a}_{g} t{a}_{g} 0 1e-10 ic={s.tr[a,g]:.6g}\nRt{a}_{g} t{a}_{g} 0 {-Tn/math.log(1-s.leak[a,g])/1e-10:.6g}\n" for a,g in R); q=run(net,[f't{a}_{g}' for a,g in R],Tn,Tn/200)[-1,1:]
        for (a,g),x in zip(R,q): s.tr[a,g]=x
        s.fire('rest',[('w',)+i for i in np.ndindex(*s.qw.shape)]+[('u',)+i for i in np.ndindex(*s.qu.shape)]); s.n['rest']+=1
    def ask(s,a,g): o=s.pass_(a,g,learn=False,th=s.k['theta']); return o['own'] if o['em'] else o['said']
