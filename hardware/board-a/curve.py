"""보드에서 잴 곡선: 단서 a와 b가 맥락 넷을 함께 겪고 맞은 수를 0~4로 늘릴 때, b만 겪은 맥락 g를 a에게 물으면 답의 펄스가 얼마나 긴가.
삶은 소자 모형으로 살고, 묻는 일은 보드 A의 부품 값으로 SPICE로 푼다. python3 curve.py count 짜임수 첫시드 | spice 짜임수 첫시드"""
import sys, os; from pathlib import Path; H=Path(__file__).resolve().parent; E=H.parents[1]/'experiments'; ARGS_=sys.argv[1:]; sys.argv=['x']; sys.path[:0]=[str(E/'bioF7Q3Three'),str(E/'bioF7Q3Spice')]
from three import *; from spice import *; from confirm import TH,KN
RON=13e3/.6; BOARD=dict(ron=RON,q=21,full=2.,swing=2*.1/RON*3.2e-3/15e-9,vos=5e-6,gbw=.35e6,slew=.16e6,ib=70e-12,gain=101.,vcmp=1e-3,tol=.01,inj=.45e-12,ioff=3e-12,rsw=8.,cpar=120e-12)
N_=4; MEM_=float(os.environ.get('MEM',.6)); RATE=20; QU_=float(os.environ.get('QU',.8)); TH_=float(os.environ.get('TH',TH))      # MEM_: 이웃의 펄스 하나가 내는 폭의 비율. 큰 메모리(이웃 20여 명)에서는 .06, 보드에서는 이웃이 하나라 키운다. 재는 동안 바꾸지 않는다. RATE: 물음 하나에 세포가 많아야 내는 펄스. 16이면 문턱이 3.47V라 DAC(3.3V)가 못 만든다. QU_: 이웃을 채우는 문턱. 1이면 부품 오차 1%에도 펄스를 하나씩 거른다
import spice as SP
def filled(p, r, S, tstop, unit, step):
    """보드의 세포. SPICE로 문턱에 닿을 때까지 풀고, 비교기의 신호를 받은 FPGA가 6us 비우고, 빈 데서 다시 푼다. 스스로 켜지는 스위치로 비우게 두면(Q3-Spice의 모형) 반쯤 켜진 채 걸리는 일이 있다"""
    out=[]; K=unit/470e-12
    for In in S:
        c=470e-12*(1+.01*r.normal()); vo,th=250e-6*r.normal(),K+p['vcmp']*r.normal(); s=0.; F=[]; span=tstop/3
        while s<tstop:
            stop=min(tstop-s,span); n=SP.opa({**p,'gbw':10e6,'slew':7e6})+f"Vr r 0 {-p['vread']}\nX 0 n o opa vos={vo}\nC n o {c} ic=0\nCp n 0 {p['cpar']}\nI n 0 1p\n"
            for j,(g,on) in enumerate(In): w=[(max(0,a-s),min(l,a+l-s)) for a,l in on if a+l>s]; n+=f"V{j} g{j} 0 {pwl(w)}\nBg{j} r m{j} I=v(r,m{j})*(v(g{j})/{p['rsw']}+1e-12)\nR{j} m{j} n {1/g}\nCi{j} g{j} m{j} {p['inj']}\n"
            d=run(n,['v(o)'],stop,1e-6); x=rise(d[:,0],d[:,1],th)
            if len(x): F.append(s+x[0]); s+=x[0]+7e-6; span=max(2*x[0],5e-5)
            elif stop<tstop-s: span*=3
            else: break
        out.append(F)
    return out
SP.filled=filled
def born_(c, hit, flip, dev): W,u,alt=pair(c,N_,hit,flip); W=dict(W,s=c); return W,u,alt,live(W,fair=1,rest=20,**dev)
def uses(m, W):      # 회로가 지닌 접점을 종류별로 센다
    L5.look_=0; T,mem_=state(m,W); a_,b_=T; own=[[],[]]
    for c in (0,1):
        for g in range(W['G']): own[c]+=[(g,x[1],round(x[2],2)) for x in voices(m,c,g) if x[0]<0]
    o=(C.c_int*(3*2*W['G']))(); words={}
    for k in {*a_,*b_}: L5.says(m.m.m,k,o); words[k]=sum(o[3*s]>0 for s in range(2*W['G']))
    return dict(묶임=len(a_)+len(b_),말=words,접점=(len(own[0]),len(own[1])),함께=len(set(a_)&set(b_)))
def one_(j):
    c,h,flip,what=j; W,u,alt,m=born_(c,h,flip,KN if what!='이상적 삶' else {}); r=dict(h=h,flip=flip,u=u,alt=alt,n=uses(m,W),tick=pulses(W,m,theta=TH_,mem=MEM_/QU_,quantum=QU_,rate=RATE)[0,:,0])
    if what=='count': return r
    S=state(m,W); y,x=solve(m,S,0,N_,seed=c,trace=True,mem=MEM_/QU_,quantum=QU_,rate=RATE,theta=TH_,**BOARD); r['spice']=y; r['쓴 소자']=len({(i,j_) for i in range(len(x['fire'])) for j_ in range(1+len(x['who']))})+sum(map(len,x['L'].values()))
    r['어긋남 20%']=solve(m,S,0,N_,seed=c,mem=MEM_/QU_,quantum=QU_,rate=RATE,theta=TH_,**{**BOARD,'d2d':.2}); return r
if __name__=='__main__':
    n=int(ARGS_[1]); ex=ProcessPoolExecutor(2); S0=int((ARGS_+['','',''])[2] or 1430400); J=[(S0+c,h,f) for c in range(n) for h in range(N_+1) for f in ((0,1) if h in (0,N_) else (0,))]
    R=list(ex.map(one_,[(*j,'count' if ARGS_[0]=='count' else '') for j in J])); m=lambda x:np.mean(x) if len(x) else float('nan')
    if ARGS_[0]=='count':
        for h in range(N_+1): X=[r['n'] for r in R if r['h']==h]; T=[x['묶임']+sum(x['말'].values())+sum(x['접점']) for x in X]; print('맞은 수',h,'묶임',m([x['묶임'] for x in X]),'세포 말',m([sum(x['말'].values()) for x in X]),'제 접점',m([sum(x['접점']) for x in X]),'모두',m(T),'가장 많을 때',max(T),'함께 묶인 세포',m([x['함께'] for x in X]))
    for k in [k for k in ('tick','spice','어긋남 20%') if k in R[0]]:
        print(k,'| 답 u의 펄스(칸)',' '.join(f"{h}:{m([r[k][r['u']] for r in R if r['h']==h and not r['flip']]):.0f}±{np.std([r[k][r['u']] for r in R if r['h']==h and not r['flip']]):.0f}" for h in range(N_+1)),'| 0인 짜임 %',' '.join(f"{100*m([r[k][r['u']]<1 for r in R if r['h']==h and not r['flip']]):.0f}" for h in range(N_+1)),'| b의 답을 바꾸면 u′의 펄스',*(f"{h}: {m([r[k][r['alt']] for r in R if r['h']==h and r['flip']]):.0f}" for h in (0,N_)),'| 다른 답',f"{max(r[k][v] for r in R for v in range(V) if v not in (r['alt'] if r['flip'] else r['u'],)):.0f}")
    if 'spice' in R[0]: a,b=(np.concatenate([r[k] for r in R]) for k in ('tick','spice')); z=(a>0)|(b>0); print('칸 모의와 상관',np.corrcoef(a[z],b[z])[0,1].round(3),'차이',(b-a)[z].mean().round(1),'±',(b-a)[z].std().round(1),'쓴 소자 가장 많을 때',max(r['쓴 소자'] for r in R))
