"""기준 없는 살핌: 관계가 복잡한 세계에서 닮은 단서를 찾는 검색과 견준다. python3 beyond.py 첫시드 수"""
import sys; from pathlib import Path; H_=Path(__file__).resolve().parent.parent; sys.path[:0]=[str(H_/'bioF7Q3Join')]
from join import *; B=dict(TAIL,own=2,readb=1,gate=.2,D=32); DF=next(x for x in DEV if x.startswith('FeFET'))
def find(W,top,pw=1.):      # 기록을 모두 두고, 닮음의 무게로 더한다. 최근 것이 답. top=0이면 모두가 말한다
    A,G=W['A'],W['G']; Y=np.full((A,G),-1); N=np.zeros((A,G,V))
    for t,(a,g,v) in enumerate(W['e1']+W['e2']): Y[a,g]=v; N[a,g]*=.5 if t>=len(W['e1']) else 1; N[a,g,v]+=1
    Y=np.where(Y>=0,N.argmax(2),-1); O=np.eye(V)[np.maximum(Y,0)]*(Y>=0)[:,:,None]; K=(Y>=0).astype(float); n=K@K.T; s=np.einsum('agv,bgv->ab',O,O); z=(s-n/V)/np.sqrt(n+3); np.fill_diagonal(z,-9); P=np.zeros((A,G),int)
    for g in range(G):
        w=np.where(Y[:,g]>=0,np.maximum(z,0)**pw,0)
        if top: th=-np.sort(-w,1)[:,[top-1]]; w=np.where(w>=th,w,0)
        P[:,g]=(w@O[:,g]).argmax(1)
    return P
def one(j):
    k,s=j; W=lm.make(k,s); o={f'검색 {t or "모두"}, 무게^{p}':lm.score(W,find(W,t,p))[1] for t in (5,20,60,0) for p in (1,3)}
    for d,n in (('ideal','이 메모리, 이상적'),(DF,'이 메모리, FeFET')): m=Join(W['A'],W['G'],s+1,d,**B); m.live(W['e1'],8).live([],20).live(W['e2'],2).live([],4); o[n]=lm.score(W,m.out())[1]
    return k,o
if __name__=='__main__':
    lo,n=map(int,sys.argv[1:]); R=pool(one,[(k,lo+i) for k in ('same','traits','face') for i in range(n)])
    for k,t in (('same','종류가 뚜렷함'),('traits','특징이 섞임'),('face','상황에 따라 무리가 다름')):
        M=[o for w,o in R if w==k]; m={x:np.array([o[x] for o in M]) for x in M[0]}; b=max((x for x in m if x[0]=='검'),key=lambda x:m[x].mean()); print(t,'| '+' | '.join(f'{x} {v.mean():.1f}' for x,v in m.items())); z=m['이 메모리, FeFET']-m[b]; print(f'   가장 나은 검색({b})과의 차이 {z.mean():+.1f} ± {1.96*z.std(ddof=1)/n**.5:.1f}',flush=True)
