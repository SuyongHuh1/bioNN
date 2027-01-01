"""기준 없는 살핌: 자료를 더 크게 쓰면. 상대의 설정은 그 자리에서 가장 나은 것(상대에게 유리)"""
from contest import *
def f(j):
    n,s,A,G=j; W=tb.world(T,n,s,A=A,G=G); u=lambda P: score(W,P)['안 겪음']; return (n,A,G),[u(mode(W,1)),max(u(search(W,t,p,1)) for t in (5,20,60,0) for p in (1,3)),max(u(factor(W,l,32,1)) for l in (1,3,8)),u(mine(W,s,DF,NEW)),u(mine(W,s,DF,dict(NEW,D=96)))]
if __name__=='__main__':
    C=[('wals',240,40),('wals',322,69),('grambank',240,40),('grambank',1000,81),('votes',173,40),('votes',173,300)]; R=pool(f,[(n,300+i,a,g) for n,a,g in C for i in range(4)]); print('겪지 않은 물음 | 가장 흔한 답 | 가장 나은 검색 | 가장 나은 행렬 분해 | 새 규칙 FeFET | 세포 96')
    for c in C: print(tb.NAME[c[0]],c[1],'x',c[2],'| '+' | '.join(f'{x:.1f}' for x in np.mean([v for k,v in R if k==c],0)),flush=True)
