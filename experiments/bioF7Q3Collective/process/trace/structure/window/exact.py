"""Independent enumeration of candidate density and scalar 8-bit writes."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import floor

counts=Counter()
for seq in product(range(3), repeat=7):
    if seq[-1]!=0:
        continue
    back=seq[-2::-1]
    if 0 not in back or back.count(1)<2:
        continue
    L=back.index(0)+1
    a=back.index(1)+1
    M=back.index(1,a)+1-a
    if a<=2 and max(L,M)>=3 and 0<=L-a-M<=2:
        assert L!=a+M
        counts[L,a,M]+=1
for (L,a,M),v in counts.items():
    assert F(v,3**7)==F(1,3)**4*F(2,3)**(L-a-M-1)*F(1,3)**(a+M-2)
    if M<3:
        assert L>=3
        for e,f in product([0,1],repeat=2):
            # Coupled score after swapping roles since M is short.
            old=2*f*(2*e-1-F(1,16))
            assert old==2*f*(2*e-1)-F(f,8)
n=sum(counts.values())
m=sum(v for (_,_,M),v in counts.items() if M>=3)
assert (n,m)==(87,7)
print('iid, 3 stable branches, fixed ordered pair')
print('gate per visit',F(n,3**7),'long per visit',F(m,3**7),'long among gate',F(m,n))
print('both directions per unordered pair, long, stationary 1539 visits',float(F(2*m*1539,3**7)))
def sat(v):
    return max(-128,min(127,v))
def digital(v):
    return sat((1 if v>=0 else -1)*((abs(v)+64)>>7))
for mult in [128,56,72,30,112,49]:
    # Compare integer common-denominator update with a dyadic real expression.
    for i,j,t in product(range(-128,128),range(-128,128),(-32,0,32)):
        x=j+mult/128*(t-i)
        assert digital(128*j+mult*(t-i))==sat((1 if x>=0 else -1)*floor(abs(x)+.5))
    print('checked multiplier',mult,'/ 128 over',256*256*3,'scalar inputs')
for a in [56,49]:
    # Exact old one-hot initialization, A and B; P is not stimulated.
    E=P=(32-a//4,a//4) if a==56 else (digital(4096-a*32),digital(a*32))
    assert P[0]>P[1]
    for target in [(0,32),(32,0)]:
        updated=tuple(digital(128*p+a*(t-e)) for p,t,e in zip(P,target,E))
        assert (updated[1]>updated[0])==(target[1]==32)
        print('ideal A/B, multiplier',a,'E target',target,'P one-hop',P,'P relay',updated)

