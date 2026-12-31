"""Q3-Join 한 벌을 ngspice로 푼다. 단서 A, 상황 G, 답 4, 세포 D. 상태(접점의 세기, 축전기의 전하, 흔적)는 모두 SPICE가 바꾼 값을 이어받고, 코드는 어느 줄을 켤지와 순서, 난수만 준다."""
import sys, os, subprocess, tempfile, math, copy, numpy as np; from pathlib import Path; H_=Path(__file__).resolve().parent; sys.path[:0]=[str(H_.parent)]
V=4; UT=8.617e-5*300.15; IB=10e-6; VR=.1; T=100e-6; CQ=10e-12; UNIT=.1      # 한 펄스 = 축전기의 0.1V
FE=dict(lev=32,nu=1.75,nd=1.46,c2c=.005,offs=.03,d2d=.1,off=1/45,Ron=559e3,Rline=500.)      # FeFET (HZO). bioF7Q3Vec/devmix.py의 값
K=dict(lr=.1,ud=.06,wd=.06,co=.05,U=2.,R=1.5,gate=.2,pool=2,flush=.3,hum=.3,free=1.2,theta=.2,grain=.4,down=.25,fade=.1,wander=.1,bias=.12,vg=.05,slip=.1,vos=50e-6,cmp=2e-3)
OPA=""".subckt opa p n o
B1 0 x I=1e-5*tanh(6.28e-5*(v(p)-v(n))/1e-5)
Rx x 0 1.6e10
Cx x 0 1e-11
Dh x hi dc
Dl lo x dc
Vh hi 0 4
Vl lo 0 -4
B2 o1 0 V=v(x)
Ro o1 o 50
.ends
.model dc D(is=1e-14 n=.05)
.model n NPN(is=1e-15 bf=200 vaf=80)
.model p PNP(is=1e-15 bf=100 vaf=60)
.model sw SW(vt=.5 vh=0 ron=10 roff=1e10)
"""
TMP=tempfile.mkdtemp(prefix='join')
def run(net,nodes,stop,step,tail=1):
    f=f'{TMP}/{os.getpid()}'; Path(f+'.cir').write_text('* q3-join\n'+OPA+net+f"\n.options reltol=1e-4 abstol=1e-13 vntol=1e-7 chgtol=1e-16 method=gear itl4=100 itl1=500\n.control\nset wr_singlescale\ntran {step} {stop} 0 {step} uic\nwrdata {f}.o {' '.join(nodes)}\nquit\n.endc\n.end\n"); r=subprocess.run(['ngspice','-b',f+'.cir'],capture_output=True,text=True,timeout=300); o=Path(f+'.o')
    if not o.exists(): o=Path(f+'.o.data')
    if not o.exists(): raise RuntimeError(r.stdout[-1500:]+r.stderr[-1500:])
    d=np.fromstring(o.read_text(),sep=' ').reshape(-1,1+len(nodes)); o.unlink()
    if d[-1,0]<.999*stop: raise RuntimeError('stopped early '+r.stdout[-800:]+r.stderr[-800:])
    return d
class Whole:
    def __init__(s,A,G,D,seed,**k):
        s.A,s.G,s.D=A,G,D; s.k={**K,**k}; s.d=FE; r=s.r=np.random.default_rng(seed); k=s.k; d=s.d; n=r.standard_normal
        s.u=np.minimum(1,abs(.3*n((A,D)))/k['U']); W=.3*n((G,V,D)); s.w=np.stack([np.clip(W/k['R'],0,1),np.clip(-W/k['R'],0,1)]); s.c=np.zeros((A,G,V))      # 접점의 세기 0~1: 단서-세포, 상황.답-세포(P,M), 직접 접점
        s.ou,s.ow,s.oc=[1+d['d2d']*n(x.shape) for x in (s.u,s.w,s.c)]; s.su=np.maximum(.2,1+d['d2d']*n(s.u.shape))      # 소자마다 다른 꺼진 전류와 빠르기
        s.qu=np.zeros((A,D)); s.qw=np.zeros((G,V,D)); s.tr=np.zeros((A,G)); s.leak=np.clip(k['fade']*(1+k['wander']*n((A,G))),.02,.5)      # 축전기의 전하(펄스), 흔적
        s.bi=k['bias']*n(V); s.g0,s.g1=1+k['vg']*n(V),1+k['vg']*n(V); s.os=k['vos']*n(200); s.log=[]; s.n=dict(learn=0,read=0,write=0,rest=0); s.pulses=0; s.film=[]
    def cond(s,w,o): d=s.d; return (d['off']*o+(1-d['off'])*w)/d['Ron']
    # 읽고, 틀린 만큼을 셈하고, 축전기에 모으는 회로 한 벌. y: 온 답(없으면 제 접점의 말, 접점이 비었으면 세포의 답)
    def pass_(s,a,g,y=None,learn=True):
        k,d,D=s.k,s.d,s.D; R0=d['Ron']; os_=iter(s.os); amp=lambda n,p,m,o: f"Vo{n} {n}p {p} {next(os_):.3g}\nX{n} {n}p {m} {o} opa\n"; net=f"Vp vp 0 5\nVm vm 0 -5\nVr row 0 {VR}\nVn rn 0 {-VR}\nRl row r1 {d['Rline']}\n"; gu=s.cond(s.u[a],s.ou[a]); gw=s.cond(s.w[:,g],s.ow[:,g]); gc=s.cond(s.c[a,g],s.oc[a,g])
        for i in range(D): net+=f"Ru{i} r1 c{i} {1/gu[i]:.6g}\nRk{i} rn c{i} {R0/d['off']:.6g}\nRf{i} c{i} o{i} {R0*.05*k['U']/VR:.6g}\nCf{i} c{i} o{i} 2e-13\n"+amp(f'c{i}_','0',f'c{i}',f'o{i}')+f"Ra{i} o{i} j{i} 1e5\nRb{i} j{i} i{i} 1e5\n"+amp(f'j{i}_','0',f'j{i}',f'i{i}')      # 세포: 켜진 단서 줄의 전류를 받아 전압으로
        for v in range(V):      # 답의 줄: 세포들의 말이 전류로 더해진다. 1 = 26mV
            for i in range(D): net+=f"RP{v}_{i} o{i} s{v} {1/gw[0,v,i]:.6g}\nRM{v}_{i} i{i} s{v} {1/gw[1,v,i]:.6g}\n"
            net+=f"Rx{v} s{v} x{v} {R0*UT*k['R']/.05:.6g}\nCx{v} s{v} x{v} 2e-13\n"+amp(f's{v}_','0',f's{v}',f'x{v}')+f"Vb{v} b{v} x{v} {UT*(s.bi[v]+k['slip']*s.r.standard_normal()):.6g}\n"
            net+=f"Rc{v} row k{v} {1/gc[v]:.6g}\nRq{v} rn k{v} {R0/d['off']:.6g}\nRh{v} k{v} kc{v} {R0:.6g}\nCh{v} k{v} kc{v} 2e-13\n"+amp(f'k{v}_','0',f'k{v}',f'kc{v}')      # 직접 접점: 세기 1 = -0.1V
        oth=lambda n,v: 'max('*(V-2)+','.join([f'v({n}{q})' for q in range(V) if q!=v][:2])+')'+''.join(f',v({n}{q}))' for q in [q for q in range(V) if q!=v][2:])
        low=lambda v: oth('kn',v); net+=''.join(f"Bkn{v} kn{v} 0 V=-v(kc{v})\n" for v in range(V)); full=f"max(max(v(kn0),v(kn1)),max(v(kn2),v(kn3)))"; net+=f"Bem em 0 V=0.5*(1+tanh(({full}-{.05*VR})/1e-4))\n"      # em: 접점이 남아 있다
        for v in range(V): net+=f"Bw{v} ww{v} 0 V=0.5*(1+tanh((v(b{v})-{oth('b',v)})/2e-5))\n"; net+=(f"Vy{v} y{v} 0 {int(v==y)}\n" if y is not None else f"By{v} y{v} 0 V=(v(em)>.5 ? 0.5*(1+tanh((v(kn{v})-{low(v)})/2e-5)) : v(ww{v}))\n")
        nodes=[f'v(x{v})' for v in range(V)]+[f'v(b{v})' for v in range(V)]+[f'v(kn{v})' for v in range(V)]+[f'v(y{v})' for v in range(V)]
        if not learn: s.n['read']+=1; q=run(net,nodes,3e-5,1e-6)[-1,1:]; return dict(x=q[:V]/UT,b=q[V:2*V]/UT,c=q[2*V:3*V]/VR,y=q[3*V:4*V])
        s.n['learn']+=1; net+=''.join(f"Ct{b} t{b} 0 1e-10 ic={max(1e-4,s.tr[b,g]):.6g}\n"+amp(f't{b}_',f't{b}','mx',f'td{b}')+f"Dt{b} td{b} mx dc\n" for b in range(s.A))+"Rmx mx vm 1e6\n"      # 흔적: 같은 상황에서 가장 새것과의 비
        net+=f"G1 vp n1 t{a} 0 {IB}\nG1b n2 vm t{a} 0 {IB}\nI2 vp n2 {IB}\nQ1 n1 n1 n2 n\nQ2 n2 n2 vm n\nQ3 vp n1 m n\nG3 m vm mx 0 {IB}\nQ4 e m vm n\nQg ge m vm n\nVge 0 ge 0\n"      # 트랜지스터 넷: 10uA x 흔적 / 가장 새 흔적
        for v in range(V): net+=f"Qs{v} cc{v} b{v} e n\nQp{v} cc{v} cc{v} vp p\nQq{v} er{v} cc{v} vp p {s.g0[v]:.5f}\nQy{v} yy{v} m vm n {s.g1[v]:.5f}\nSa{v} yy{v} er{v} y{v} 0 sw\nBz{v} yn{v} 0 V=1-v(y{v})\nSb{v} yy{v} 0 yn{v} 0 sw\nRe{v} er{v} ve{v} {VR/IB}\nCe{v} er{v} ve{v} 1e-11\n"+amp(f'e{v}_','0',f'er{v}',f've{v}')      # 온 것 - 말한 것. 1 = 0.1V
        net+=f"Bg gat 0 V=0.5*(1+tanh(({'+'.join(f'v(y{v})*v(ve{v})' for v in range(V))}-{k['gate']*VR/IB}*i(Vge)-{k['cmp']*.1*s.r.standard_normal():.3g})/1e-4))\nBzz z 0 V=i(Vge)/{IB}\nVwin win 0 PWL(0 0 4e-5 0 4.01e-5 1 {4.01e-5+T} 1 {4.02e-5+T} 0)\nVra ramp 0 PWL(0 0 4.01e-5 0 {4.01e-5+T} {.05*k['U']})\n"      # 문턱, 경사 전압
        for i in range(D):      # 거꾸로 읽기: 같은 접점에 틀린 만큼을 걸어 세포 쪽에서 받는다
            for m,n_ in ((0,'P'),(1,'M')): net+=''.join(f"R{n_}b{v}_{i} ve{v} {n_}n{i} {1/gw[m,v,i]:.6g}\n" for v in range(V))+f"R{n_}r{i} {n_}n{i} {n_}o{i} {R0*k['R']:.6g}\nC{n_}r{i} {n_}n{i} {n_}o{i} 2e-13\n"+amp(f'{n_}{i}_','0',f'{n_}n{i}',f'{n_}o{i}')
        h=lambda: 1+k['hum']*s.r.standard_normal(); kw=k['lr']*d['lev']/k['R']; ku=k['lr']*d['lev']/k['U']
        for i in range(D):
            net+=f"Bon{i} on{i} 0 V=0.5*(1+tanh((-v(o{i})-v(ramp))/1e-4))*v(win)*v(gat)\n"      # 세포의 전압이 클수록 오래 켜진다
            for v in range(V): z=h(); net+=f"Cw{v}_{i} qw{v}_{i} 0 {CQ} ic={s.qw[g,v,i]*UNIT:.6g}\nBw{v}_{i} 0 qw{v}_{i} I={z*kw*k['U']*UNIT*CQ/T/VR:.6g}*v(ve{v})*v(on{i})-{z*kw*k['wd']*k['R']*(gw[0,v,i]-gw[1,v,i])*R0*UNIT*CQ/T:.6g}*v(z)*v(win)*v(gat)\n"
            z=h(); net+=f"Cu{i} qu{i} 0 {CQ} ic={s.qu[a,i]*UNIT:.6g}\nBu{i} 0 qu{i} I={z*ku*UNIT*CQ/T:.6g}*((v(Mo{i})-v(Po{i}))/{VR}-({k['ud']/.05}*(-v(o{i}))+{k['co']})*v(z))*v(win)*v(gat)\n"
        q=run(net,nodes+[f'v(ve{v})' for v in range(V)]+['v(z)','v(gat)']+[f'v(qw{v}_{i})' for v in range(V) for i in range(D)]+[f'v(qu{i})' for i in range(D)],5e-5+T,1e-6)[-1,1:]; p=4*V; s.qw[g]=q[p+V+2:p+V+2+V*D].reshape(V,D)/UNIT; s.qu[a]=q[-D:]/UNIT; s.qu[a]=np.where((s.u[a]<=0)&(s.qu[a]<0),0,s.qu[a])
        o=dict(x=q[:V]/UT,b=q[V:2*V]/UT,c=q[2*V:3*V]/VR,y=q[3*V:4*V],e=q[p:p+V]/VR,z=q[p+V],gate=q[p+V+1]); s.log.append(o); s.fire('pool',[('w',g,v,i) for v in range(V) for i in range(D)]+[('u',a,i) for i in range(D)]); return o
    # 쓰는 회로: 축전기가 두 펄스를 넘으면 한 펄스씩 덜어 내며 쓴다. 쉴 때는 남은 양이 난수 전압보다 크면 한 펄스 쓰고 비운다
    def fire(s,how,L):
        k,d=s.k,s.d; P=[]
        for l in L:
            q=(s.qw if l[0]=='w' else s.qu)[l[1:]]; hi=k['pool'] if how=='pool' else max(k['flush'],s.r.random())
            if abs(q)>=hi*.98: P.append((l,q,hi+k['cmp']/UNIT*s.r.standard_normal()))      # 문턱 가까이 온 것만 회로에 올린다
        if P:
            n=1 if how=='rest' else int(max(abs(q) for _,q,_ in P))+1; net='.param t1=2e-7\n'; per=2e-6; pw=lambda a,b: 'PULSE(0 1 {} 1e-8 1e-8 {} {})'.format(a,b-a-1e-8,per); net+=f"Vd de 0 {pw(1e-7,4e-7)}\nVc co 0 {pw(5e-7,8e-7)}\nVw wr 0 {pw(9e-7,1.9e-6)}\n"; nodes=[]; J=[]
            for j,(l,q,hi) in enumerate(P):
                up=q>0; sg=1 if up else -1
                if l[0]=='w': m=(1,0)[int(not up)]; other=s.w[(m,)+l[1:]]; dev=(m,)+l[1:] if other>.5/d['lev'] else (1-m,)+l[1:]; grow=dev[0]==(0 if up else 1); x0=s.w[dev]
                else: dev=l[1:]; grow=up; x0=s.u[dev]
                a=d['nu'] if grow else d['nd']; c=1-math.exp(-a); J.append((l,dev,grow)); err=math.hypot(d['c2c'],d['offs'])*s.r.standard_normal()
                net+=f"Cq{j} q{j} 0 {CQ} ic={abs(q)*UNIT:.6g}\nCh{j} h{j} 0 1e-12 ic=0\nBh{j} 0 h{j} I=v(de)*2e-5*((v(q{j})>(v(h{j})>.5 ? {min(hi,1)*UNIT:.6g} : {hi*UNIT:.6g}) ? 1 : 0)-v(h{j}))\nCn{j} n{j} 0 1e-12 ic=0\nBn{j} 0 n{j} I=v(co)*(v(h{j})>.5 ? 1 : 0)*{1e-12/2.9e-7+0:.6g}\nBq{j} q{j} 0 I=v(wr)*(v(h{j})>.5 ? 1 : 0)*{CQ*UNIT/.99e-6:.6g}\nCs{j} s{j} 0 1e-9 ic={x0:.6g}\n"      # 문턱(이력 있음), 센 펄스 수, 덜어 내기, 소자의 상태
                if l[0]=='w': net+=f"Bs{j} 0 s{j} I=v(wr)*(v(h{j})>.5 ? 1 : 0)*{(1 if grow else -1)*1e-9*6/d['lev']/1e-6:.6g}*tanh(max(0,v(n{j})/{d['lev']}{err:+.6g}*(v(n{j})>.5 ? 1 : 0)-({'' if grow else '-'}(v(s{j})-{x0:.6g})))*300)*tanh(max(0,{'1-v(s'+str(j)+')' if grow else 'v(s'+str(j)+')'})*300)\n"      # 읽어 보며 기준에서 끊는다
                else: net+=f"Bs{j} 0 s{j} I=v(wr)*(v(h{j})>.5 ? 1 : 0)*{(1 if grow else -1)*1e-9*a/c/d['lev']*s.su[dev]/.99e-6:.6g}*(1-{c:.6g}*v(s{j}))*tanh(max(0,{'1-v(s'+str(j)+')' if grow else 'v(s'+str(j)+')'})*300)\n"
                nodes+=[f'v(q{j})',f'v(s{j})',f'v(n{j})']
            q=run(net,nodes,n*per,2e-8)[-1,1:].reshape(-1,3); s.n['write']+=1
            for (l,dev,grow),(qq,x,cnt) in zip(J,q):
                p=round(cnt); s.pulses+=p; X=s.w if l[0]=='w' else s.u; X[dev]=min(1,max(0,x+(s.d['c2c']*p**.5*s.r.standard_normal() if l[0]=='u' else 0))); Q=s.qw if l[0]=='w' else s.qu; Q[l[1:]]=np.sign(Q[l[1:]])*qq/UNIT
        if how=='rest': s.qw[:]=0; s.qu[:]=0
    # 직접 접점에 쓰기: 정한 만큼 달라질 때까지. to_zero: 비우기
    def own(s,L):
        d=s.d; net='Vw wr 0 PWL(0 0 1e-7 0 1.1e-7 1 2.8e-5 1 2.81e-5 0)\n'
        for j,(i,amt) in enumerate(L):
            grow=amt>0; n=abs(amt)*d['lev']; p=int(n)+(s.r.random()<n%1); goal=1e9 if amt==-9 else p/d['lev']+math.hypot(d['c2c'],d['offs'])*s.r.standard_normal()*(p>0); a=d['nu'] if grow else d['nd']; c=1-math.exp(-a); x0=s.c[i]; s.pulses+=min(p,40)
            net+=f"Cs{j} s{j} 0 1e-9 ic={x0:.6g}\nBs{j} 0 s{j} I=v(wr)*{(1 if grow else -1)*1e-9*a/c/d['lev']*2/.5e-6:.6g}*(1-{c:.6g}*v(s{j}))*tanh(max(0,{goal:.6g}-({'' if grow else '-'}(v(s{j})-{x0:.6g})))*300)*tanh(max(0,{'1-v(s'+str(j)+')' if grow else 'v(s'+str(j)+')'})*300)\n"
        q=run(net,[f'v(s{j})' for j in range(len(L))],2.9e-5,5e-8)[-1,1:]; s.n['write']+=1
        for (i,amt),x in zip(L,q): s.c[i]=min(1,max(0,x)) if amt!=-9 else max(0,x if x>.01 else 0)
    def event(s,a,g,y):
        s.tr[a,g]=1; o=s.pass_(a,g,y); lived=s.c[a,g].max()>0      # 흔적을 채우고 배운다
        if not lived and s.seen[a,g]:      # 비어 있다 = 동의받았다. 세포가 다르게 말할 때만 다시 쥔다
            if s.pass_(a,g,learn=False)['b'].argmax()!=y: s.own([((a,g,y),s.k['grain'])])
        else:
            L=[((a,g,y),s.k['grain'])]+[((a,g,v),-s.k['down']) for v in range(V) if v!=y and s.c[a,g,v]>0]; s.own(L); [s.c.__setitem__((a,g,v),0) for v in range(V) if v!=y and s.c[a,g,v]<.1]
        s.seen[a,g]=True
    def rest(s,release=True):
        R=[tuple(x) for x in np.argwhere(s.seen)]
        for i in s.r.permutation(len(R)): s.pass_(*R[i])
        gone=[]
        for a,g in R:
            if s.c[a,g].max()<=0: continue
            o=s.pass_(a,g,learn=False); y=int(o['c'].argmax()); 
            if release and o['b'][y]-max(o['b'][v] for v in range(V) if v!=y)>=s.k['free']: gone+=[((a,g,v),-9) for v in range(V) if s.c[a,g,v]>0]
        if gone: s.own(gone)
        Tn=1e-3; net=''.join(f"Ct{a}_{g} t{a}_{g} 0 1e-10 ic={s.tr[a,g]:.6g}\nRt{a}_{g} t{a}_{g} 0 {-Tn/math.log(1-s.leak[a,g])/1e-10:.6g}\n" for a,g in R); q=run(net,[f't{a}_{g}' for a,g in R],Tn,Tn/200)[-1,1:]      # 흔적이 샌다
        for (a,g),x in zip(R,q): s.tr[a,g]=x
        s.fire('rest',[('w',)+i for i in np.ndindex(*s.qw.shape)]+[('u',)+i for i in np.ndindex(*s.qu.shape)]); s.n['rest']+=1
    def live(s,ep,naps,release=True,watch=None):
        if not hasattr(s,'seen'): s.seen=np.zeros((s.A,s.G),bool)
        n=len(ep)
        for i,(a,g,y) in enumerate(ep):
            s.event(a,g,y)
            for _ in range(i*naps//n,(i+1)*naps//n): s.rest(release); s.look(watch)
        if not n:
            for _ in range(naps): s.rest(release); s.look(watch)
        return s
    def look(s,i):
        if i is not None: o=s.pass_(*i,learn=False); s.film.append(dict(x=o['b'].tolist(),c=o['c'].tolist(),true=s.c[i].tolist(),trace=float(s.tr[i])))
    def ask(s,a,g): o=s.pass_(a,g,learn=False); return int(o['c'].argmax()) if o['c'].max()>s.k['theta'] else int(o['b'].argmax())
