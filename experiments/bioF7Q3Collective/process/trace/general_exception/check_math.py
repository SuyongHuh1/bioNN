"""Exact arithmetic for the fixed-chain contrast, independent of the simulation."""
from fractions import Fraction as F

def dot(x,y):
    return sum(a*b for a,b in zip(x,y))

def mask(i,center,own=False):
    # Logical 48 R columns plus the shared per-output bias.
    def width(j):
        if j==i:return 12
        if own or j==3:return 0
        return 8 if center in (i,j) else 0
    return [F(7 if k%4<2 else -7,8) if k<width(j) else F(0)
            for j in range(4) for k in range(12)]+[F(1)]

for own in (False,True):
    print('self' if own else 'native')
    first=[]
    for mid in [0,1]:
        R=[mask(j,mid) for j in range(3)]
        W=[mask(i,mid,own) for i in range(2)]
        ((a,b),(c,d),(p,q))=[[dot(r,w) for w in W] for r in R]
        det=a*d-b*c
        assert b==c and det>0 and 0<a<64 and 0<d<64
        gamma=[(p*d-q*c)/det,(a*q-b*p)/det]
        assert gamma[0]*a+gamma[1]*c==p and gamma[0]*b+gamma[1]*d==q
        first.append(q/16)
        limit=2*gamma[1]
        assert (limit<0)==(mid==0)
        print('  center','SE'[mid],'K',a,b,c,d,p,q,
              'first',first[-1],float(first[-1]),'limit',limit,float(limit))
        # Start with matched histories. Update the difference of new-old
        # margins directly as a vector, without using K to do the update.
        for order in ['SE'*128, 'SSSESEE'*64]:
            vec=[F(0)]*49
            for j,x in enumerate(order):
                i=int(x=='E')
                r=(2*i-dot(R[i],vec))/32
                vec=[v+r*w for v,w in zip(vec,W[i])]
                S,E,P=[dot(h,vec) for h in R]
                assert P==gamma[0]*S+gamma[1]*E
                if j==order.index('E'):assert P==first[-1]
            assert abs(P-limit)<F(1,10000)
            print('  steps',len(order),'last P margin difference',float(P))
    assert first[0]-first[1]==-F(49,128)
    print('  first interaction',first[0]-first[1])
