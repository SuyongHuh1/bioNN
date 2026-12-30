"""조건 3: a와 b가 함께 겪은 n개 가운데 맞은 수를 하나씩 늘리며, a가 b의 답 u 쪽으로 끌리는 정도를 잰다. python3 direction.py 시드 개수"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','bioF7Q3Tell')); lo,N=int(sys.argv[1]),int(sys.argv[2]); sys.argv=['x']
from world import *; from concurrent.futures import ProcessPoolExecutor; import statistics as st, random
def one(j):
    s,n,others=j; out=[]; r=np.random.default_rng(s*7+n); G=n+1; g=n; A=2+others; a_=r.integers(0,V,n); off=r.integers(1,V,n); order=r.permutation(n); u=int(r.integers(0,V))
    rest=[]
    if others:
        rule=r.integers(0,V,(8,G)); rest=[(c,q,int(rule[c%8,q])) for c in range(2,A) for q in range(G) if r.random()<.6]
    for hit in range(n+1):
        ok=set(order[:hit].tolist()); b_=[int(a_[q]) if q in ok else int((a_[q]+off[q])%V) for q in range(n)]
        e=[(0,q,int(a_[q])) for q in range(n)]+[(1,q,b_[q]) for q in range(n)]+[(1,g,u)]+rest; e=e*3; random.Random(s).shuffle(e)
        put5(.02,3,1); m=Mem(A,G,s); m.live(e,8); m.live([],6)
        E=[0.]*V
        for w,v,x,tie,*_ in voices(m,0,g):
            if w>=0: E[v]+=x*tie
        for who,v,x,tie,lit in circle(m,0,g): E[v]+=x*tie
        q_=(C.c_int*64)(); f_=(C.c_float*64)(); T=[]
        for c in (0,1): k_=L5.ties(m.m.m,c,q_,f_); T.append({q_[i]:f_[i] for i in range(k_)})
        out.append((E[u]-(sum(E)-E[u])/(V-1),sum(T[0][c]*T[1][c] for c in T[0] if c in T[1])))
    return s,n,others,out
if __name__=='__main__':
    import json; ex=ProcessPoolExecutor(2); res=[]
    for others in (0,32):
        for n in (4,8,12):
            R=list(ex.map(one,[(s,n,others) for s in range(lo,lo+N)])); res+=R
            P=[[x[3][h][0] for x in R] for h in range(n+1)]; T=[[x[3][h][1] for x in R] for h in range(n+1)]
            down=sum(x[3][h+1][0]<x[3][h][0]-1e-6 for x in R for h in range(n)); up=sum(x[3][h+1][0]>x[3][h][0]+1e-6 for x in R for h in range(n))
            t_up=sum(x[3][h+1][1]>x[3][h][1]+1e-6 for x in R for h in range(n)); t_dn=sum(x[3][h+1][1]<x[3][h][1]-1e-6 for x in R for h in range(n)); se=[2.02*st.stdev(p)/len(p)**.5 for p in P]; ends=sum(x[3][n][0]>x[3][0][0]+1e-6 for x in R); print('묶임 커짐',t_up,'작아짐',t_dn,'| 양 끝에서 커진 시드',ends,'/',N,'| 끌림의 95% 반폭',[round(z,2) for z in se]); print('다른 단서',others,'n',n,'끌림',[round(st.mean(p),2) for p in P],'함께 묶임',[round(st.mean(p),2) for p in T],'한 칸씩: 커짐',up,'작아짐',down,'그대로',N*n-up-down,flush=True)
    json.dump(res,open('direction.json','w'))
