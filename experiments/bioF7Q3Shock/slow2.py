import sys; sys.path.insert(0,'.'); from confirm import *
I=lambda **k: dict(NEW,**k); K={'새 규칙':(NEW,20),'lr.05':(I(lr=.05,shock=40),20),'lr.05 쉼40':(I(lr=.05,shock=40),40),'lr.03 쉼20':(I(lr=.03,shock=60),20),'lr.03 쉼80':(I(lr=.03,shock=60),80),'lr.05 약한벌 쉼40':(I(lr=.05,shock=40,wd=.15,ud=.06,co=.01,all=.01),40),'lr.03 약한벌 쉼80':(I(lr=.03,shock=60,wd=.15,ud=.06,co=.01,all=.01),80),'lr.03 더약한 쉼80':(I(lr=.03,shock=60,wd=.05,ud=.04,co=.0,all=.01),80),'lr.05 D96':(I(lr=.05,shock=40,D=96),40),'lr.15':(I(lr=.15,shock=13),20)}
def f(j):
    F,s,d=j; W=mk(F,s); u=W['cat']==1; o={}
    for n,(k,z) in K.items(): m=Join(W['A'],W['G'],s+1,d,**k).live(W['e1'],8).live([],z); o[n]=100*(m.out()==W['Z'])[u].mean()
    return F,d,o
if __name__=='__main__':
    R=pool(f,[(F,740+i,d) for F in (3,8) for d in ('ideal',DF) for i in range(6)])
    for n in K: print(n.ljust(16),' '.join(f"{F}{d[:2]} {np.mean([o[n] for f_,d_,o in R if (f_,d_)==(F,d)]):.0f}" for F in (3,8) for d in ('ideal',DF)))
