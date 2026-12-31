"""틀린 만큼을 셈하는 회로 하나를 ngspice로 푼다. 짝 맞춘 NPN 넷이 전류원 하나를 나눠 쓰고(softmax), PNP 거울이 그 전류를 뒤집어 "온 것"의 전류와 만나게 한다. 만나는 곳의 전류가 온 것 − 말한 것이다. python3 tail.py [물음 수]"""
import sys, subprocess, tempfile, numpy as np; from pathlib import Path
V=4; UT=8.617e-5*300.15; IB=10e-6
def solve(X, Y, vos=0., mis=0., temp=27., seed=0, beta=200, va=80):
    """X: 답마다의 점수(1 = 26 mV), Y: 온 답. vos: 트랜지스터의 어긋남(V), mis: 거울의 어긋남"""
    r=np.random.default_rng(seed); o=vos*r.standard_normal(V); a=1+mis*r.standard_normal(V); b=1+mis*r.standard_normal(V); n=len(X); t=np.arange(n)
    pwl=lambda v:'PWL('+' '.join(f'{k+1e-3 if k else 0:.4f} {x:.7g} {k+.999:.4f} {x:.7g}' for k,x in enumerate(v))+')'
    net=f"""* tail
.model n NPN(is=1e-15 bf={beta} vaf={va})
.model p PNP(is=1e-15 bf=100 vaf=60)
.temp {temp}
Vp vp 0 5
Vm vm 0 -5
* 전류원: 거울 하나
Rref 0 r {(5-.6)/IB:.5g}
Qr r r vm n
Qt e r vm n
"""
    for v in range(V):      # 말한 것의 전류는 두 트랜지스터 거울로 뒤집혀 h로 나오고, 온 것의 전류는 그 답의 s로 들어온다
        net+=f"""Vb{v} b{v} 0 {pwl(X[:,v]*UT+o[v])}
Qs{v} c{v} b{v} e n
Qp{v} c{v} c{v} vp p
Qq{v} h{v} c{v} vp p {a[v]:.5f}
Vs{v} h{v} 0 0
Is{v} 0 s{v} {pwl((Y==v)*IB*b[v])}
Vt{v} s{v} 0 0
"""
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/'a.cir'; f.write_text(net+f"\n.options reltol=1e-5 abstol=1e-14\n.control\nset wr_singlescale\ntran .02 {n} 0 .02\nwrdata {d}/o "+' '.join(f'i(Vs{v}) i(Vt{v})' for v in range(V))+"\nquit\n.endc\n.end\n"); q=subprocess.run(['ngspice','-b',str(f)],capture_output=True,text=True)
        D=np.loadtxt(Path(d)/'o.data') if (Path(d)/'o.data').exists() else np.loadtxt(Path(d)/'o')
    k=[np.argmin(abs(D[:,0]-(i+.5))) for i in t]; S=D[k][:,1:]; return (S[:,1::2]-S[:,0::2])/IB,S[:,0::2]/IB
if __name__=='__main__':
    n=int(sys.argv[1]) if len(sys.argv)>1 else 200; r=np.random.default_rng(1); X=r.normal(size=(n,V))*1.2; Y=r.integers(V,size=n); P=np.exp(X); P/=P.sum(1,keepdims=True); E=np.eye(V)[Y]-P
    for name,k in (('그대로',{}),('트랜지스터 3 mV, 거울 5%',dict(vos=.003,mis=.05)),('같음, 50도',dict(vos=.003,mis=.05,temp=50))):
        e=[]; g=[]
        for s in range(1 if not k else 8): S,I=solve(X,Y,seed=s,**k); e.append(S-E); g.append((S.argmax(1)==Y).mean())
        e=np.array(e); print(f'{name}: 물음 {n}개, 틀린 만큼의 오차 평균 {abs(e).mean():.3f}, 가장 큰 것 {abs(e).max():.3f} (전체 폭 2)',flush=True)
