"""고른 부품의 데이터시트 값으로 회로를 다시 푼다. python3 check_spice.py speak | learn | pwm 주기(us) [OPA2333]"""
import sys, os; from pathlib import Path; E = Path(__file__).resolve().parents[2]/'experiments'
RON = 13e3/.6      # 가장 센 말(1)의 저항
if sys.argv[1] == 'speak':
    sys.path[:0] = [str(E/'bioF7Q3Spice')]; from confirm import *
    BOARD = dict(ron=RON,q=21,full=2.,swing=2*.1/RON*3.2e-3/15e-9,vos=5e-6,gbw=.35e6,slew=.16e6,ib=70e-12,gain=101.,vcmp=1e-3,tol=.01,inj=.45e-12,ioff=3e-12,rsw=8.,cpar=120e-12)      # OPA2333, TMUX1112, TLV1702, 15nF, 430k
    def go(j):
        s,w = j; W,m = born(s,w); S = state(m,W); J = np.random.default_rng(s).permutation(len(W['Q']))[:20]; return W['y'][J],pulses(W,m,theta=TH)[J][:,:,0],np.array([solve(m,S,*W['Q'][i][:2],seed=s,**BOARD) for i in J])
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(go,[(400+i,w) for i in range(5) for w in TWO]))
    y,a,b = (np.concatenate(x) for x in zip(*R)); z = (a > 0)|(b > 0); h = a.max(1) > 0; print(f'내보내기: 물음 {len(y)}, 칸 모의와 상관 {np.corrcoef(a[z],b[z])[0,1]:.3f}, 가장 긴 답이 같음 {100*(a.argmax(1)==b.argmax(1))[h].mean():.1f}%, 펄스만의 정답 {100*(b.argmax(1)==y).mean():.1f} (칸 모의 {100*(a.argmax(1)==y).mean():.1f})')
if sys.argv[1] == 'learn':
    sys.path[:0] = [str(E/'bioF7Q3Learn')]; from confirm import *
    class Board(Analog):      # 경주와 쓰기 모두 MCP6022
        def __init__(s, seed): super().__init__(seed,vcmp=1.5e-3,ib=1e-12,ioff=3e-12,rline=8.,blank=5e-6)
        def __call__(s, what, *a): s.p.update(dict(gbw=10e6,slew=7e6,vos=250e-6)); return super().__call__(what,*a)
    def go(s): a = Board(s); r = M.live(s,a)[0]; W = np.array(a.log['쓰기'],float); Q = np.array(a.log['경주'],float); return s,{k:round(v) for k,v in r.items()},float((W[:,4]-W[:,3]).std()),float((Q[:,0]==Q[:,1]).mean())
    with ProcessPoolExecutor(4) as ex:
        for r in ex.map(go,range(400,408)): print('배우기',*r,flush=True)
if sys.argv[1] == 'pwm':      # 줄의 전압 대신 켜는 시간의 비율로 (1-흔한 정도)를 준다. 470pF, 기준 1.5V
    sys.path[:0] = [str(E/'bioF7Q3Learn')]; from analog import *; r = np.random.default_rng(0); D = []
    for _ in range(40):
        n = int(r.integers(2,7)); w,y = r.uniform(.3,1,n),r.uniform(.5,1,n); G = (1/21+(1-1/21)*w)/RON; I = .1*(G*y).sum(); t = 1.0*470e-12/I; T = float(sys.argv[2])*1e-6; A = dict(gbw=.35e6,slew=.16e6) if sys.argv[3:] == ['OPA2333'] else dict(gbw=10e6,slew=7e6); net = opa(A)+f"X 0 n o opa vos=250e-6\nC n o 470p ic=0\nCp n 0 120p\nI n 0 70p\n"
        for i in range(n): net += f"V{i} g{i} 0 PULSE(0 1 0 2e-8 2e-8 {y[i]*T-2e-8} {T})\nVd{i} d{i} 0 -.1\nB{i} d{i} m{i} I=v(d{i},m{i})*(v(g{i})/3+1e-12)\nR{i} m{i} n {1/G[i]}\nCj{i} g{i} m{i} .45p\n"
        d = spice(net,['v(o)'],1.6*t,1e-6); k = np.where(d[:,1] >= 1)[0]; D.append(((d[k[0]-1,0]+(1-d[k[0]-1,1])/(d[k[0],1]-d[k[0]-1,1])*(d[k[0],0]-d[k[0]-1,0]))/t-1) if len(k) else np.nan)
    print(f'폭으로 준 경주 40번: 닿는 때가 식보다 평균 {100*np.nanmean(D):+.1f}%, 흩어짐 {100*np.nanstd(D):.1f}%, 못 닿음 {np.isnan(D).sum()}')
