"""한 번에 모두 본다: 예외와 변화, 여덟 세계, 큰 세계 셋, 종류 48, 섞인 특징. run(설정들, 첫시드, 크기)"""
import sys; from pathlib import Path; H_=Path(__file__).resolve().parent.parent; sys.path[:0]=[str(H_/'bioF7Q3Join'),str(H_/'bioF7Q3Cost')]
from explode import *; import numpy as np
def grow(W,s,d,k): return Join(W['A'],W['G'],s+1,d,**k).live(W['e1'],8).live([],20)
def mix_(j):
    F,s,d,S=j; W=mk(F,s); u=W['cat']==1; return F,[100*(grow(W,s,d,k).out()==W['Z'])[u].mean() for k in S.values()]
def many(j):
    s,d,S=j; W=lm.qw.world(s,A=384,K=48,G=32); q=[(a,g) for (a,g,c) in W['Q'] if c=='안 겪음']; y=[W['Z'][a,g] for a,g in q]; return [100*np.mean([P[a,g]==v for (a,g),v in zip(q,y)]) for P in (grow(W,s,d,k).out() for k in S.values())]
def both(X,d,n,rho): return np.array([100*np.mean([np.array(w[f'{d}|{n}|{a}/{b}|{rho}|changed'])*np.array(w[f'{d}|{n}|{a}/{b}|{rho}|exception']) for a,b in CE3]) for w in X])
def run(S,lo,ne=10,nl=3,nm=6,Fs=(2,3,4,5,6,8),dev=None,say=True):
    out={}
    for d in dev or [DF]:
        X=pool(exam,[(lo+i,[d],S,(0,.2)) for i in range(ne)]); L=table2(pool(life2,[(w,lo+i,[d],S) for w in [*WORLD,'same','traits','face'] for i in range(nl)])); K=np.array(pool(many,[(lo+i,d,S) for i in range(nm)])); R=pool(mix_,[(F,lo+i,d,S) for F in Fs for i in range(nm)])
        for i,n in enumerate(S):
            x=small(L,d+'|'+n)[:,:,:5]; o={'예외0':both(X,d,n,0),'예외.2':both(X,d,n,.2),'여덟':np.nanmean(x,2).mean(0),'못들':np.nanmean(x[:,:,4],0),**{w:np.array(L[d+'|'+n][w])[:,[1,4]] for w in ('same','traits','face')},'종류48':K[:,i],**{F:np.array([v[i] for f,v in R if f==F]) for F in Fs}}; out[d,n]=o
            if say: print(f"{d[:5]} {n:30s} 예외·변화 {o['예외0'].mean():.0f} {o['예외.2'].mean():.0f} | 여덟 {o['여덟'].mean():.1f} 못들 {o['못들'].mean():.0f} | 큰(안겪/바뀜) "+' '.join('%.0f/%.0f'%tuple(o[w].mean(0)) for w in ('same','traits','face'))+f" | 종류48 {o['종류48'].mean():.0f} | 특징 "+' '.join(f'{F}:{o[F].mean():.0f}' for F in Fs),flush=True)
    return out
if __name__=='__main__':
    N=dict(B,act=1); S={'지금':B}
    for D in (32,64):
        for w,a,k in ((.2,.01,0),(.2,.01,.3),(.2,.01,1),(.2,.0,.3),(.2,.0,1),(.1,.0,1),(.2,.01,3)): S[f'D{D} wd{w} all{a} sh{k}']=dict(N,D=D,wd=w,all=a,shock=k)
    run(S,800)
