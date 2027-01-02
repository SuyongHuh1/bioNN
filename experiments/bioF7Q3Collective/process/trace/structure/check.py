"""Deterministic rational checks for the conditional analysis, no trained data."""
from fractions import Fraction as F
from itertools import combinations, product
from functools import cache

S, E, P = 0, 1, 2
a, b = F(9,16), F(15,64)
s, c = a-b, 1-a
worlds = ((S,1), (S,-1), (E,1), (E,-1))
vertices = tuple(range(4))
edges = tuple(combinations(vertices,2))


def route():
    # AA, BA, AB, BB on the fast axis. Both polarities and all subsets.
    x = (F(0), F(1,4), F(1), F(5,4))
    margins = []
    for n, sign in product((3,4), (-1,1)):
        for ids in combinations(vertices,n):
            y = [sign*x[i] for i in ids]
            width = max(y)-min(y)
            u = [(v-min(y))/width for v in y]
            bits = [(v > F(1,2), abs(v-F(1,2))>F(2,5)) for v in u]
            assert len(set(bits)) == n
            margins += [abs(v-t) for v in u for t in (F(1,10),F(1,2),F(9,10))]
    assert min(margins)==F(1,10)
    print("fast axis 3 or 4 inputs, both signs, minimum relative margin", min(margins))


def evidence():
    # Full marginal under independent draws of the eight flip masks.
    masks = (0,0,1,3,4,6,7,7)
    count = 0
    for n in range(5):
        # Translation-invariant because the masks are iid. I = [0,n).
        for lo,hi in combinations(range(n+2),2):
            hi -= 1
            m = hi-lo
            for neighbor in (False, True):
                q = 1 if neighbor else 2
                total = 0
                for path in product(masks, repeat=n):
                    e = sum(z&1 for z in path)%2
                    f = sum((z>>q)&1 for z in path[lo:hi])%2
                    total += 2*f*(2*e-1)
                expected = F(1,2**n) if neighbor and n==m and m else 0
                assert F(total,8**n)==expected
                count += 1
    print("nested interval cases with individual mask sequences enumerated",count)


def dot(x,y):
    assert len(x)==len(y)==49
    return sum(p*q for p,q in zip(x,y))


def col(k):
    return 1 if k%4<2 else -1


def linked(graph,i,j):
    return i==j or tuple(sorted((i,j))) in graph


def chain(mid):
    return tuple((i,j) for i,j in edges if mid in (i,j) and j<=P)


@cache
def read(graph,i):
    return tuple(F(7,8)*col(k) if j==i or (k<8 and linked(graph,i,j)) else F(0)
                 for j in vertices for k in range(12))+(F(1),)


@cache
def write(i, owner):
    return tuple(col(k)*(F(1,8) if k>=8 and j==i else
                         F(3,64) if k<8 and j==owner else F(0))
                 for j in vertices for k in range(12))+(b,)


def boost(graph,i):
    # Old rule including bias, only private columns multiplied by four.
    return tuple(v*(4 if k//12==i and k%12>=8 else 1)/32
                 for k,v in enumerate(read(graph,i)))


def pd(matrix, semidefinite=False):
    # Positive pivots via an exact Schur complement.
    while matrix:
        d = matrix[0][0]
        if semidefinite and d==0:
            assert not any(matrix[0])
            matrix=[row[1:] for row in matrix[1:]]
            continue
        assert d>0
        matrix = [[row[k]-row[0]*matrix[0][k]/d for k in range(1,len(matrix))]
                  for row in matrix[1:]]


def matrices():
    for bits in product((0,1),repeat=6):
        graph = tuple(e for e,on in zip(edges,bits) if on)
        K = [[dot(read(graph,j),write(i,i)) for i in vertices] for j in vertices]
        for i,j,p in product(vertices, repeat=3):
            if not linked(graph,i,p):
                continue
            w = write(i,p)
            assert sum(map(abs,w))==F(71,64) and dot(w,w)==F(553,4096)
            assert dot(read(graph,j),w)==b+c*(i==j)+s*linked(graph,p,j)
        assert all(K[j][i]==K[i][j] for i,j in edges)
        pd(K)
        shifted = [[v-F(7,64)*(i==j) for j,v in enumerate(row)]
                   for i,row in enumerate(K)]
        pd(shifted, semidefinite=True)
    cycle=((0,1),(1,2),(2,3),(0,3))
    v=(1,-1,1,-1)
    assert all(sum(dot(read(cycle,j),write(i,i))*v[i] for i in vertices)==F(7,64)*v[j]
               for j in vertices)
    print("64 undirected four-branch graphs, stable ordinary kernel, square minimum",F(7,64))


def private():
    H,L,q,h = F(253,8), F(51,2), F(53,4), F(57,8)
    for (mid,y),name in zip(worlds,'ABCD'):
        graph = chain(mid)
        I,J,t,z=(H,L,q,h) if mid==S else (L,H,h,q)
        for i in (S,E):
            ks = tuple(dot(read(graph,j),boost(graph,i))*32 for j in (S,E,P))
            assert ks==((I,q,t) if i==S else (q,J,z))
        rho = 1-J/32
        assert 0<rho<1
        start = (I/16-1,q/16-1,t/16-1)
        for f in (F(1,32),1/J):  # first E, then limit
            end=[v+k*(y-start[1])*f for v,k in zip(start,(q,J,z))]
            assert min(end[S],y*end[E],end[P] if name=='A' else -end[P])>0
        if name=='D':
            print("boost only, D asymptotic S margin",end[S],float(end[S]))
    same = -1+2*(q*(L-q)+h*(H-q))/(H*L-q*q)
    print("boost only, both S and E repeatedly new, A=C at limit",same,float(same))


def direct(mid,y,runs, use_bit=True):
    # Explicit read and write in logical 48 columns and 1 bias.
    # All branches had an old observation. No world/label enters the gate.
    graph=chain(mid)
    state=(F(0),)*49
    last=[-1]*4
    p,marked=None,False
    moves=[]
    def margin(j):
        return -1+dot(read(graph,j),state)
    for step,i in enumerate(runs):
        moved = (p is not None and (marked or not use_bit) and p!=i and linked(graph,p,i) and last[p]!=last[i])
        owner = p if moved else i
        if moved:
            moves.append(step)
        obs = 1 if i==S else y
        error = obs-margin(i)
        state = tuple(x+error*w for x,w in zip(state,write(i,owner)))
        marked = (marked and p==i) or obs!=last[i]
        last[i],p=obs,i
        yield tuple(margin(j) for j in (S,E,P))
    expected = [runs.index(E)] if use_bit or y==1 else [
        j for j in range(1,len(runs)) if runs[j]!=runs[j-1]]
    assert moves==expected


def transfer():
    print("world, P after S, first E, first S return, limit, guaranteed P signed margin")
    for (mid,y),name in zip(worlds,'ABCD'):
        t,z=(a,b) if mid==S else (b,a)
        r=y+1-2*a
        p0=2*t-1
        p1=p0+t*r
        p2=p1-a*t*r
        limit=p2+a*a*r*(z-a*t)/(1-a*a)
        want=1 if name=='A' else -1
        floor=min(want*x for x in (p1,p2,limit))
        assert floor>=F(1397,12800)
        print(name,*(f"{float(k):+.8f}" for k in (p0,p1,p2,limit)),floor)
        for length in (1,3,17):
            # Exact finite regression. The proof treats all run lengths.
            runs=[S]*length
            for n in range(48):
                runs += [E if n%2==0 else S]*(1+n%3)
            turns=0
            for i,(xs,xe,xp) in enumerate(direct(mid,y,runs)):
                if i<length:
                    assert (xs,xe,xp)==(1,-1+2*a,p0)
                    continue
                turns+=runs[i]!=runs[i-1]
                k=(turns-1)//2
                expected=limit+(p1-limit)*a**(2*k) if turns%2 else limit+(p2-limit)*a**(2*k)
                assert xp==expected and want*xp>=floor
                assert min(xs,y*xe)>=1-2*a*a
    no_move=-1+2*(a+b)/(1+a)
    assert no_move==F(1,50)
    print("without move A=C as both recur",no_move)
    print("S and E lower bound",1-2*a*a)
    graph=chain(S)
    w=write(S,S)
    rows=[(F(0),)*49 for _ in range(3)]
    def scores(j):
        return tuple(int(k==0)+dot(read(graph,j),theta) for k,theta in enumerate(rows))
    for observed in [1]*6+[2]*6:
        delta=[int(k==observed)-v for k,v in enumerate(scores(S))]
        rows=[tuple(u+d*v for u,v in zip(row,w)) for row,d in zip(rows,delta)]
        assert scores(S)[observed]==1
        assert scores(E)[observed]==a
    assert scores(E)==(1-a,0,a)
    print("second target at the same source leaves neighbor scores",*scores(E))
    assert 1-a<a and 2*a-1==F(1,8)
    assert b+s+c==1


def no_bit():
    """Post-scope algebra check. Drop the pending bit only."""
    for (mid,y),name in zip(worlds,'ABCD'):
        runs=([S]*5+[E]*3)*12
        actual=list(direct(mid,y,runs,False))
        if y==1:
            assert actual==list(direct(mid,y,runs))
            continue
        t,z=(a,b) if mid==S else (b,a)
        p0=2*t-1
        pair=-2*a*(t-a*z)
        ceiling=max(p0+pair,p0+pair/(1-a*a))
        assert ceiling==(F(-2945,8192) if mid==S else F(-317,800))
        turns=0
        for i,(xs,xe,xp) in enumerate(actual):
            if i<runs.index(E):
                continue
            turns+=runs[i]!=runs[i-1]
            l=turns//2
            expect=p0+pair*(1-a**(2*l))/(1-a*a)
            if turns%2:
                expect-=2*a*t*a**(2*l)
            assert xp==expect and xp<=ceiling<0 and min(xs,-xe)>=1-2*a*a
        print("without extra bit, P upper bound",name,ceiling)


if __name__=='__main__':
    route()
    evidence()
    matrices()
    private()
    transfer()
    no_bit()
