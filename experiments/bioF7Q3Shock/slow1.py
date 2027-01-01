import sys; sys.path.insert(0,'.'); from confirm import *
I=lambda **k: dict(NEW,**k); K={'새 규칙':(NEW,20),'쉼 100':(NEW,100),'lr.2':(I(lr=.2),20),'lr.3':(I(lr=.3),20),'gate0':(I(gate=0),20),'약한 벌':(I(wd=0,all=.0125,ud=.04,co=0,gate=0),20),'약한 벌 쉼100':(I(wd=0,all=.0125,ud=.04,co=0,gate=0),100),'약한 벌 lr.3':(I(wd=0,all=.0125,ud=.04,co=0,gate=0,lr=.3),20),'wd.1 co0 쉼100':(I(wd=.1,co=0,ud=.05),100),'안 비움':(I(free=99),20),'안 비움 쉼100':(I(free=99),100),'비움 2.5':(I(free=2.5),20),'비움 2.5 쉼100':(I(free=2.5),100)}
def f(j):
    F,s,d=j; W=mk(F,s); u=W['cat']==1; o={}
    for n,(k,z) in K.items(): m=Join(W['A'],W['G'],s+1,d,**k).live(W['e1'],8).live([],z); o[n]=100*(m.out()==W['Z'])[u].mean()
    return F,d,o
if __name__=='__main__':
    R=pool(f,[(F,740+i,d) for F in (3,8) for d in ('ideal',DF) for i in range(6)])
    for n in K: print(n.ljust(16),' '.join(f"{F}{d[:2]} {np.mean([o[n] for f_,d_,o in R if (f_,d_)==(F,d)]):.0f}" for F in (3,8) for d in ('ideal',DF)))
