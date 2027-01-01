"""기준 없는 살핌: 섞인 특징의 수 F를 늘린다. 경우의 수는 4^F. 단서는 240개로 같고 상황은 특징마다 10개다. python3 explode.py 첫시드 수
표: 사람이 모든 경우를 정의해 단서마다 어느 경우인지 정확히 알려 준 표. 같은 경우의 단서들이 이 상황에서 낸 답의 다수결"""
import sys; from beyond import *
def mk(F,s,A=240):
    r=np.random.default_rng(s*107+F); G=10*F; z=r.integers(V,size=(A,F)); j=np.repeat(np.arange(F),10)[r.permutation(G)]; P=np.array([r.permutation(V) for _ in range(G)]); X=P[np.arange(G)[None],z[:,j]]; E=r.random((A,G))<.05; X=np.where(E,(X+r.integers(1,V,size=(A,G)))%V,X); L=r.random((A,G))<.5
    say=lambda v:int(v) if r.random()>=.1 else int((v+r.integers(1,V))%V); e=[(a,g,say(X[a,g])) for a in range(A) for g in range(G) if L[a,g] for _ in range(r.choice((1,2,3)))]; return dict(A=A,G=G,Z=X,e1=[e[i] for i in r.permutation(len(e))],e2=[],cat=np.where(L,0,np.where(E,-1,1)),z=z)
def one_(j):
    F,s=j; W=mk(F,s); A,G=W['A'],W['G']; r=np.random.default_rng(s); N=np.zeros((A,G,V)); [N.__setitem__((a,g,v),N[a,g,v]+1) for a,g,v in W['e1']]; c=W['z']@(V**np.arange(F)); S=(c[:,None]==c).astype(float); T=np.einsum('ab,bgv->agv',S,N); P=(T+1e-3*r.random(T.shape)).argmax(2); u=W['cat']==1; acc=lambda P:100*(P==W['Z'])[u].mean()
    o={'모든 경우를 적은 표':acc(P)}; R=[acc(find(W,t,p)) for t in (5,20,60,0) for p in (1,3)]; o['검색 (가장 나은 것)']=max(R)
    for d,n,k in (('ideal','이 메모리, 이상적',{}),(DF,'이 메모리, FeFET',{}),(DF,'이 메모리, FeFET, 세포 64',dict(D=64))): o[n]=acc(Join(A,G,s+1,d,**{**B,**k}).live(W['e1'],8).live([],20).out())
    return F,o
if __name__=='__main__':
    lo,n=map(int,sys.argv[1:]); Fs=(1,2,3,4,5,6,8); R=pool(one_,[(F,lo+i) for F in Fs for i in range(n)])
    for F in Fs: M=[o for f,o in R if f==F]; d=np.array([o['이 메모리, FeFET']-o['검색 (가장 나은 것)'] for o in M]); print(f'특징 {F}, 경우 {4**F:6d} | '+' | '.join(f'{k} {np.mean([o[k] for o in M]):.1f}' for k in M[0])+f' | FeFET−검색 {d.mean():+.1f} ± {1.96*d.std(ddof=1)/n**.5:.1f}',flush=True)
