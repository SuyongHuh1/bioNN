"""정의 3번의 두 검산. python3 direction_check.py
1) 최적의 증거를 묶음 나누기 전수로 계산해, 단서가 여럿일 때도 3번이 성립하는지 본다. 2) 정리 14의 점화식에 무작위 방문을 넣는다."""
import math, random
def parts(xs):
    if not xs: yield []; return
    x,*r=xs
    for p in parts(r):
        yield [[x]]+p
        for i in range(len(p)): yield p[:i]+[[x]+p[i]]+p[i+1:]
def like(vals,V,eps): return sum(math.prod((1-eps) if v==y else eps/(V-1) for v in vals)/V for y in range(V))
def evid(D,g,V,eps,al,u,v):      # D[단서][상황]은 답이나 None. 단서 0이 g를 묻는다. 묶음의 사전확률은 CRP(al)
    num=[0.]*V
    for P in parts(list(range(len(D)))):
        w=1.; mine=[]
        for B in P:
            w*=al*math.factorial(len(B)-1)
            for s in range(len(D[0])):
                xs=[D[c][s] for c in B if D[c][s] is not None]
                if s==g and 0 in B: mine=xs
                elif xs: w*=like(xs,V,eps)
        for y in range(V): num[y]+=w*math.prod((1-eps) if x==y else eps/(V-1) for x in mine)/V
    return math.log(num[u]/num[v])
def optimum():
    rng=random.Random(1)
    for nc in (2,3,5):
        bad=c=0
        for _ in range(400 if nc<5 else 250):
            V=2; S=4; eps=rng.choice([.02,.1,.2]); al=rng.choice([.5,1,2]); D=[[rng.choice([0,1,1]) for _ in range(S)]+[None] for _ in range(nc)]; D[1][S]=1
            mis=[s for s in range(S) if D[0][s]!=D[1][s]]
            if not mis: continue
            s=rng.choice(mis); D2=[r[:] for r in D]; D2[1][s]=D[0][s]; c+=1; bad+=evid(D2,S,V,eps,al,1,0)<evid(D,S,V,eps,al,1,0)-1e-9
        print('최적, 단서',nc,': 어긴 경우',bad,'/',c)
def tie(a,b,visits,p,theta,w,E=2.,eta=.2):
    h=0.; seen=set(); tr=[]
    for s in visits:
        seen.add(s); H=sum(b[x]==a[x] for x in seen); F=len(seen)-H; L=sum(p[x][b[x]] for x in seen); I=sum(w[x]*(1-p[x][b[x]]) for x in seen if b[x]==a[x])
        if I>=theta: x=E*(H-L); h+=eta*max(-1,min(1,(x-F)/max(1,x+F)))
        else: h-=eta if H else eta*F
        h=max(0.,min(1.,h)); tr.append(h)
    return tr
def recursion():
    r=random.Random(3); bad=up=c=0
    while c<40000:
        n=r.randint(1,10); V=r.choice([2,3,4]); a=[r.randrange(V) for _ in range(n)]; b=[r.choice([a[i],r.randrange(V)]) for i in range(n)]; mis=[i for i in range(n) if a[i]!=b[i]]
        if not mis: continue
        c+=1; i=r.choice(mis); b2=b[:]; b2[i]=a[i]; p=[[r.random()*.95 for _ in range(V)] for _ in range(n)]; w=[r.uniform(.1,1) for _ in range(n)]; vis=[r.randrange(n) for _ in range(r.randint(1,40))]; th=r.choice([.01,.3,1.])
        x,y=tie(a,b,vis,p,th,w),tie(a,b2,vis,p,th,w); bad+=any(q<z-1e-9 for z,q in zip(x,y)); up+=y[-1]>x[-1]+1e-9
    print('정리 14:',c,'번 가운데 h가 작아진 경우',bad,', 끝에서 커진 경우',up)
if __name__=='__main__': optimum(); recursion()
