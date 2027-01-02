"""Exact arithmetic in the fixed-mask idealization, independent of test data."""
from fractions import Fraction as F

def pattern(p, neighbors):
    return {12*p+i for i in range(12)} | {12*a+i for a in neighbors for i in range(8)}

def kernel(a,b):
    return 1+F(49,64)*len(a&b)

def solve(r,w,prior,k):
    selfgain=kernel(r,w)
    return kernel(prior,w)*(1-(1-selfgain/32)**k)/selfgain

def direct(r,w,prior,k):
    values=[F(0)]*49
    def vec(cols):
        return [F(7,8)*((1 if i%4<2 else -1) if i in cols else 0) for i in range(48)]+[F(1)]
    def dot(row):
        return sum(a*b for a,b in zip(row,values))
    a,b=vec(r),vec(w)
    for _ in range(k):
        delta=(1-dot(a))/32
        values=[x+delta*y for x,y in zip(values,b)]
    return dot(vec(prior))

if __name__=='__main__':
    read=[pattern(0,[1]),pattern(1,[0,2]),pattern(2,[1])]
    for source in [0,1]:
        for name,write in [('native',read[source]),('self',pattern(source,[])),
                           ('swap',pattern(0,[2]) if source==0 else read[source])]:
            out=[]
            for j in range(3):
                for k in [1,6,24]:
                    h=solve(read[source],write,read[j],k)
                    assert h==direct(read[source],write,read[j],k)
                    if k==6:out.append(h)
            want=[1,1,int(source==1 or name=='swap')]
            assert [int(x>F(1,2)) for x in out]==want
            print('ABC'[source],name,*[f'{float(x):.6f}' for x in out])
    print('54 exact recurrence checks passed')
