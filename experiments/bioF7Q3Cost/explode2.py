"""기준 없는 살핌: 특징이 많을 때 무너지는 것이 옅어짐 때문인가. 세포 64"""
from explode import *
K={'지금 규칙, 세포 32':{},'나눈 옅어짐 .2/.03, 64':dict(D=64,act=1,wd=.2,all=.03),'나눈 옅어짐 .2/.01, 64':dict(D=64,act=1,wd=.2,all=.01),'옅어짐 .02, 64':dict(D=64,wd=.02,ud=.02,co=.02),'옅어짐 .02, 32':dict(wd=.02,ud=.02,co=.02),'옅어짐 .01, 64':dict(D=64,wd=.01,ud=.01,co=.01)}
def f(j):
    F,s=j; W=mk(F,s); u=W['cat']==1; return F,{n:100*(Join(W['A'],W['G'],s+1,DF,**{**B,**k}).live(W['e1'],8).live([],20).out()==W['Z'])[u].mean() for n,k in K.items()}
if __name__=='__main__':
    R=pool(f,[(F,700+i) for F in (1,3,4,5,6,8) for i in range(8)])
    for F in (1,3,4,5,6,8): M=[o for q,o in R if q==F]; print(f'특징 {F} | '+' | '.join(f'{k} {np.mean([o[k] for o in M]):.1f}' for k in K),flush=True)
