"""지금의 모델 (2027-01-01, Q3-Join의 새 규칙). 논문과 보드는 이것을 쓴다.
배움은 join.cpp, 회로는 spice4/real4.py. 어떻게 정했나: ../bioF7Q3Shock, spice4/README.md.
    m = model(단서 수, 상황 수, 시드); m.live([(단서, 상황, 답), ...], 쉼); m.live([], 쉼); m.out()
python3 model.py 로 작은 세계 하나를 돌려 본다. 먼저 sh build.sh"""
from join import *
MODEL=dict(TAIL,own=2,readb=1,gate=.2,D=48,lr=.1,      # 직접 접점, 공유 세포 48개, 배우는 빠르기
    act=1,wd=.3,all=.01,                               # 답 쪽: 켜진 세포는 켜진 만큼(0.3u), 모두는 아주 조금(0.01) 옅어진다
    ud=.1,co=.03,                                      # 단서 쪽: 옅어짐과 적은 세포만 켜게 하는 벌
    wipe=.5,sure_=.5)                                  # 절반 넘게 믿은 답이 틀리면 그 줄에 지우는 펄스를 (믿음 - 0.5) x 0.5 x 32개
BEFORE=dict(TAIL,own=2,readb=1,gate=.2,D=32)           # 앞의 규칙. 초안의 값은 아직 이것이다
def model(A,G,seed,device='FeFET (HZO)',**k): return Join(A,G,seed,device,**{**MODEL,**k})
if __name__=='__main__':
    W=lm.qw.world(1,A=384); ag=np.array([(a,g) for a,g,_ in W['Q']]); c=np.array(W['c'])
    for n,k in (('지금의 모델',MODEL),('앞의 규칙',BEFORE)): P=Join(W['A'],W['G'],2,'FeFET (HZO)',**k).live(W['e1'],8).live([],20).live(W['e2'],2).live([],4).out()[ag[:,0],ag[:,1]]==W['y']; print(n,' '.join(f'{q} {100*P[c==q].mean():.0f}' for q in KIND))
