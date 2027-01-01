"""작은 회로의 크기를 규칙 모형으로 고른다: 변화와 예외(story), 그리고 특징이 섞인 겪지 않은 칸(mix)."""
import sys; from pathlib import Path; H_=Path(__file__).resolve().parent; sys.path[:0]=[str(H_.parent)]
from join import *; from tiny import tiny
OLD=dict(TAIL,own=2,readb=1,gate=.2); WIPE=dict(OLD,act=1,wd=.3,ud=.1,co=.03,all=.01,wipe=.5,sure_=.5); DF='FeFET (HZO)'
def days(s,sc,u,v,M,N,rho=0.,k=2,n=2):
    for t in range(k+n):
        w=v if sc=='changed' and t<k else u; r=np.random.default_rng([s,t]); ep=([(0,N,v)] if t<k else [])+[(c,N,int((w+r.integers(1,V))%V) if rho and r.random()<rho else w) for c in M]; yield [ep[i] for i in r.permutation(len(ep))]
def story(j):
    s,A,N,D,rho,k,b,a=j; e,v,u,z,M,O=tiny(s,A,N,A//2-1); o=[]
    for sc in ('changed','exception'):
        m=Join(A,N+1,s*7+1,DF,**{**k,'D':D}); m.live(e,b).live([],a)
        for ep in days(s,sc,u,v,M,N,rho): m.live(ep,1).live([],3)
        o.append(m.out()[0,N]==(u if sc=='changed' else v))
    return o
def combo(s,A,F,per,X=2,lived=.6):      # 단서마다 특징 F개(값 X가지), 상황마다 그 가운데 하나가 답을 정한다
    r=np.random.default_rng([s,A,F]); G=F*per; n=X**F; c=np.concatenate([r.permutation(n) for _ in range(A//n+1)])[:A]; z=np.array([[(q//X**f)%X for f in range(F)] for q in c]); j=np.repeat(np.arange(F),per)[r.permutation(G)]; P=np.array([r.permutation(V)[:X] for _ in range(G)]); Y=P[np.arange(G)[None],z[:,j]]; L=r.random((A,G))<lived; e=[(a,g,int(Y[a,g])) for a in range(A) for g in range(G) if L[a,g]]; return Y,L,[e[i] for i in r.permutation(len(e))],z,j
def mix(j):
    s,A,F,per,X,D,k,b,a=j; Y,L,e,z,_=combo(s,A,F,per,X); P=Join(A,Y.shape[1],s*7+1,DF,**{**k,'D':D}).live(e,b).live([],a).out(); return 100*(P==Y)[~L].mean(),len(e)
if __name__=='__main__':
    for A,N,rho,b,a in ((6,4,0,12,4),(8,4,.2,6,2)):
        for n,k in (('앞 규칙',OLD),('새 규칙',WIPE),('지우기 없음',dict(WIPE,wipe=0))): R=np.array(pool(story,[(s,A,N,6,rho,k,b,a) for s in range(400)])); print(f'단서 {A} 엇갈림 {rho} {n}: 변화 {100*R[:,0].mean():.0f} 예외 {100*R[:,1].mean():.0f} 둘 다 {100*R.all(1).mean():.0f}',flush=True)
    for A,F,per,X in ((8,3,3,2),(12,3,3,2),(16,3,3,2),(16,2,4,4),(16,4,3,2)):
        for D in (6,8):
            for b,a in ((6,6),(8,12)):
                o=[]
                for k in (OLD,WIPE): R=np.array(pool(mix,[(s,A,F,per,X,D,k,b,a) for s in range(200)])); o.append(R[:,0].mean())
                print(f'단서 {A} 특징 {F}(값 {X}, 조합 {X**F}) 상황 {F*per} 세포 {D} 쉼 {b}+{a}: 앞 {o[0]:.0f} 새 {o[1]:.0f} | 걸음 약 {R[:,1].mean()*(b+a+1):.0f}',flush=True)
