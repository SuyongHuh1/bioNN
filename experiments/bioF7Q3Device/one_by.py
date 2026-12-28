"""One property of a device at a time. argv: list of (name, knobs), number of seeds"""
import sys
from device import *; from life1 import *
use('device')
I=dict(lev=200,spread=.1,offs=.03,rho=0,shake=0,fail=0)
V=eval(sys.argv[1])
S=range(int(sys.argv[2])) if len(sys.argv)>2 else range(4)
with ProcessPoolExecutor(2) as ex: R=list(ex.map(life1,[(s,{**I,**k},'one',{}) for _,k in V for s in S]))
for i,(n,_) in enumerate(V):
    g=R[i*len(S):(i+1)*len(S)]; f=lambda q: st.mean(r[q] for r in g); print(f"{n:24s} 평균 {f('전체 평균'):5.1f} (낮은 {min(r['전체 평균'] for r in g):.0f}) 규칙 {f('겪은 것, 규칙'):.0f} 두가지 {f('겪은 것, 두 가지'):.0f} 새 {f('새 조합'):.0f} 예외 {f('예외, 셋 넘게'):.0f} 이사 {f('옮긴 단서, 겪음'):.0f} 비트 {f('비트'):.0f} 켜진 {f('켜진 세포'):.0f}",flush=True)
