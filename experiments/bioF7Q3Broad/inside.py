"""Inside: which cells does each hidden group have, what do they know, and why is an answer wrong?"""
import sys
from broad import *; from life1 import *
use('broad'); I=dict(rho=0,offs=0,spread=0,shake=0,fail=0); AL=dev('AlOx/HfO2',verify=3,shake=0,fail=0); WW={'무리32':dict(K=32),'맥락64':dict(A=256,G=64)}
M_.ties.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_void_p]; M_.says.argtypes=[C.c_void_p,C.c_int,C.c_void_p]
def groups(s,A,G,K,move=.1,late=.125):      # the same draws as world1: who belongs where at the end
    r=random.Random(s*13+3); ev=lambda: [(r.randrange(16),r.randrange(8)) for d in ((7,21) if r.random()<.5 else (r.choice((7,21)),))]
    g1=[i%K for i in range(A)]; r.shuffle(g1); f1={(k,g):ev() for k in range(K) for g in range(G)}; [ev() for k in range(K) for g in (2,5)]
    new=set(r.sample(range(A),int(late*A))); mv=set(r.sample([a for a in range(A) if a not in new],int(move*A))); return [(k+r.randrange(1,K))%K if a in mv else k for a,k in enumerate(g1)],mv,new
def look(w,k,s,verbose=1):
    W=WW[w]; x=world1(s,**W); K=W.get('K',4); A,G=x['A'],x['G']; X={p:{(d,b,y) for d,b,y in e} for p,e in x['T'].items()}; grp,mv,new=groups(s,A,G,K)
    m=One(A,G,s,**k); drive1(m,x['ep'],random.Random(s*7+2)); m.nap(2)
    q_=(C.c_int*64)(); w_=(C.c_float*64)(); ties={}; use_=defaultdict(list)
    for a in range(A): n=M_.ties(m.m,a,q_,w_); ties[a]=[(q_[i],w_[i]) for i in range(n)]; [use_[c].append(a) for c,h in ties[a] if h>.5]
    rule={q:[Counter(frozenset(X[a,g]) for a in range(A) if grp[a]==q).most_common(1)[0][0] for g in range(G)] for q in range(K)}
    o=(C.c_int*(6*G))(); big={c:L for c,L in use_.items() if len(L)>=3}; fit={}; own_=defaultdict(list)
    for c,L in big.items():
        q=Counter(grp[a] for a in L).most_common(1)[0][0]; M_.says(m.m,c,o); S_=[{(o[3*z],o[3*z+1],o[3*z+2]) for z in (2*g,2*g+1) if o[3*z]} for g in range(G)]; fit[c]=(q,sum(S_[g]==rule[q][g] for g in range(G))/G,sum(not S_[g] for g in range(G))/G,len(L),max(Counter(grp[a] for a in L).values())/len(L)); own_[q].append(c)
    ok=Counter(); P=x['kinds']['새 조합']; right={a:any(fit.get(c,(None,))[0]==grp[a] for c,h in ties[a] if h>.5) for a in range(A)}
    for p in P: r_={(d,int(b),int(y)) for d,b,y in m.read(*p)}; t=X[p]; ok[('제 세포' if right[p[0]] else '딴 세포' if [1 for _,h in ties[p[0]] if h>.5] else '세포 없음'),'맞음' if r_==t else '침묵' if not r_ else '빠짐' if r_<t else '덤' if t<r_ else '틀림']+=1
    n=lambda C_: Counter(len(v) for v in C_)
    print(w,s,f"큰 세포 {len(big)} (참 {K}) 무리당 {dict(n(own_[q] for q in range(K)))} | 세포가 규칙을 아는 정도 {st.mean(f[1] for f in fit.values()):.2f} 빈 맥락 {st.mean(f[2] for f in fit.values()):.2f} 순도 {st.mean(f[4] for f in fit.values()):.2f} | 단서가 든 세포 수 {dict(Counter(sum(h>.5 for _,h in ties[a]) for a in range(A)).most_common(4))}"); print('    새 조합 %',{' '.join(a):round(100*b/len(P),1) for a,b in ok.most_common(8)},flush=True)
if __name__ == '__main__':
    lo = int(sys.argv[1]); N_ = dict(form=1,even=1,whole=1)
    for w in WW:
        for n,k in (('이상적 전',I),('이상적 후',{**I,**N_}),('AlOx 전',AL),('AlOx 후',{**AL,**N_})):
            for s in (lo,lo+1): print(n,end=' '); look(w,k,s)
