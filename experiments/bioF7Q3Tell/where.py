
import sys, json; from world import *
from concurrent.futures import ProcessPoolExecutor
def f(j):
    n,k,s=j; W=world(s); m=live(W,**k); q=(C.c_int*64)(); fl=(C.c_float*64)(); by=defaultdict(list); top={}
    for a in range(W['A']):
        z=L5.ties(m.m.m,a,q,fl); t=[(fl[i],q[i]) for i in range(z)]; [by[x].append(W['kind'][a]) for _,x in t]; top[a]=max(t)[1] if t else None
    maj={c:Counter(v).most_common(1)[0][0] for c,v in by.items()}; r=Counter(); N=0
    old=[g for g in range(W['G']) if g not in W['ch']]; h={(a,g) for a,g,v in W['e1']}
    for a in range(W['A']):
        for g in old:
            if (a,g) in h or True:
                pass
            if (a,g) in h: continue
            N+=1; c=top[a]; true=W['Z'][a,g]; ans=m.ask(a,g)[0]
            if c is None: r['묶인 데 없음']+=1; continue
            good=maj[c]==W['kind'][a]; w=[(o[2],o[1]) for o in voices(m,a,g) if o[0]==c]; w=max(w) if w else None
            r[('제 무리 ' if good else '남의 무리 ')+('말 없음' if not w else '맞는 말' if w[1]==true else '틀린 말')]+=1; r['답 맞음']+=ans==true
            if good and w and w[1]==true and ans!=true: r['맞는 말을 다른 세포가 덮음']+=1
    return n,{k:100*v/N for k,v in r.items()}
if __name__=='__main__':
    S=json.loads(sys.argv[1]); out=defaultdict(list)
    with ProcessPoolExecutor(2) as ex: [out[n].append(r) for n,r in ex.map(f,[(n,k,s) for n,k in S.items() for s in range(int(sys.argv[2]))])]
    for n,g in out.items(): K=sorted({k for r in g for k in r}); print(n,' '.join(f"{k} {np.mean([r.get(k,0) for r in g]):.0f}" for k in K))
