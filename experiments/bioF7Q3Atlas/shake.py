"""Shake every number that was chosen by hand, one at a time, and every flaw a device could have. How precise must each be?"""
from worlds import *
W = {'기준':{},'옮김':dict(move=.3),'두 얼굴':dict(faces=1),'예외':dict(exc=.1),'섞임':dict(exc=.05,chance=.1,noise=1,move=.15)}
K0 = {**Local.knobs,**NEW}
P = dict(back=(.7,1,1.2,1.7,2),foe=(.5,1,3,4),fade=(0,.1,.5,1),join=(2.5,3,4,4.5),spare=(.5,2,4),mstep=(.25,.75,1),born=(4.1,5.5,6.5),wborn=(8,10,12,16),qborn=(9,14,16),lead=(0,16,48,64),tau=(8000,16000,64000,128000),hold=(12,48),span=(50,120,160),tire=(0,.06,.25),n=(1,3))
KO = dict(back='되돌아오는 전류',foe='미는 계수',fade='옅어짐',join='묶음 접점의 처음 세기',spare='군더더기 깎기',mstep='묶음 접점 한 칸',born='새 제 접점',wborn='묶음의 새 가지',qborn='새 묶음의 가지',lead='앞서 출발',tau='앞섬이 식는 때',hold='켜져 있는 때',span='밤의 한 번',tire='남을 위해 켜지면 식음',n='듣는 창(틱)',rho='배선 저항 ρ',leak='쉬는 접점 누설',off='꺼진 접점 누설',offs='문턱 어긋남(고정)',spread='문턱 편차(비율)',shake='쓰기 편차',fail='쓰기 실패',lose='전류 놓침')
D = dict(rho=(0,.1,.3),leak=(0,.01,.03),off=(0,.03,.1),offs=(.1,.2),spread=(.1,.3,.5),shake=(.3,.6,1),fail=(.1,.3,.5),lose=(.02,.05,.1))
def go(lo, N, sets):
    J = [(w,kn,s) for kn in [{}]+[{k:v} for S in sets for k,V in S.items() for v in V] for w in W.values() for s in range(lo,lo+N)]
    with ProcessPoolExecutor(2) as ex: R = iter(list(ex.map(run,J,chunksize=2)))
    get = lambda: [mean([next(R) for _ in range(N)]) for _ in W]; b = get(); print('새 조합의 변화 (겪은 것의 변화)\n'+' '*30+''.join(f'{k:>16s}' for k in W)+'\n'+'지금 값'.ljust(30)+''.join(f"{r['new']:10.1f} {r['seen']:5.1f}" for r in b))
    for S in sets:
        for k,V in S.items():
            for v in V: r = get(); d = [x['new']-y['new'] for x,y in zip(r,b)]; print(f'{KO[k]} {K0[k]:g} → {v:g}'.ljust(30)+''.join(f"{q:+10.1f} ({x['seen']-y['seen']:+3.0f})" for q,x,y in zip(d,r,b))+('   ◀' if min(d) < -5 else ''),flush=True)
if __name__ == '__main__': go(int(sys.argv[1]),int(sys.argv[2]),{'p':[P],'d':[D]}[sys.argv[3]])
