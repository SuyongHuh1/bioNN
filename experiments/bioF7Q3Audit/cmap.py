"""Wang 외 2026(Nature)의 배우는 규칙(인지 지도, 식 1~4)을 news.py와 같은 세계에 넣는다. 논문의 과제가 아니라 내가 옮긴 것이다.
자리 = 단서와 (맥락, 답). 행동 = 맥락(가는 것과 오는 것). 경험 하나 = 단서 --맥락--> (맥락, 답)과 그 거꾸로. 답 = 단서의 자리 + 맥락의 행동에 가장 가까운 (맥락, 답).
다시 겪기: all 겪은 것 모두, last 칸마다 마지막 것만(옛것을 지움), new 새로 온 것만. python3 cmap.py [book]"""
import random, sys, os, numpy as np, statistics as st, itertools as it; from collections import defaultdict; from concurrent.futures import ProcessPoolExecutor
def world(s,A,G,K,V,ch,heard,exc):      # news.py의 go와 같은 순서로 뽑는다
    r=random.Random(s*17+3)
    while True:
        R=[[r.randrange(V) for _ in range(G)] for _ in range(K)]
        if min(sum(x!=y for x,y in zip(R[p],R[q])) for p in range(K) for q in range(p))>=G/2: break
    kind=[i%K for i in range(A)]; P=[(a,g) for a in range(A) for g in range(G)]; r.shuffle(P); old=set(P[:round(.6*len(P))]); odd={p:(R[kind[p[0]]][p[1]]+r.randrange(1,V))%V for p in sorted(old) if r.random()<exc}; e1=[(a,g,odd.get((a,g),R[kind[a]][g])) for a,g in sorted(old) for _ in range(3)]; r.shuffle(e1)
    C_=r.sample(range(G),ch); R2=[list(x) for x in R]
    for k in range(K):
        for g in C_: R2[k][g]=(R[k][g]+r.randrange(1,V))%V
    H_={(a,g) for a in range(A) for g in C_ if r.random()<heard}; e2=[(a,g,R2[kind[a]][g]) for a,g in sorted(H_) for _ in range(3)]; r.shuffle(e2)
    sets={'들음':[p for p in H_],'옛것만 겪음':[(a,g) for a,g in old if g in C_ and (a,g) not in H_ and (a,g) not in odd],'한 번도 안 겪음':[(a,g) for a in range(A) for g in C_ if (a,g) not in old and (a,g) not in H_],'안 바뀐 칸':[(a,g) for a,g in old if g not in C_ and (a,g) not in odd],'예외':[(a,g) for a,g in odd if g not in C_]}
    return e1,e2,sets,lambda n,a,g: odd[a,g] if n=='예외' else R2[kind[a]][g]
def go(j):
    s,W,(D,eta,ep1,ep2,replay,*note)=j; A,G,K,V=W[:4]; e1,e2,sets,true=world(s,*W); r=np.random.default_rng(s); Q=r.normal(size=(A+G*V,D)); U=.1*r.normal(size=(2*G,D))
    def learn(E,ep):
        E=np.array(sorted(set(E))); F=np.concatenate([np.c_[E[:,0],E[:,1],A+E[:,1]*V+E[:,2]],np.c_[A+E[:,1]*V+E[:,2],G+E[:,1],E[:,0]]])
        for _ in range(ep):
            for b in np.array_split(r.permutation(len(F)),max(1,len(F)//16)):
                o,a,n=F[b].T; e=Q[n]-Q[o]-U[a]; np.add.at(Q,n,-eta*e); np.add.at(U,a,eta*e)      # 식 3, 4
    learn(e1,ep1); book={}
    def ask(a,g): return book[a,g] if (a,g) in book else int(np.argmin(((Q[a]+U[g]-Q[A+g*V:A+g*V+V])**2).sum(1)))
    def write(E): [book.pop((a,g),None) for a,g,_ in E]; book.update({(a,g):v for a,g,v in dict.fromkeys(E) if ask(a,g)!=v})      # 예외 목록: 배우고 난 지도가 틀리는 칸만 적는다
    if note: write(e1)
    last={(a,g):v for a,g,v in e1+e2}; learn({'all':e1+e2,'last':[(*k,v) for k,v in last.items()],'new':e2}[replay],ep2)
    if note: write(e2)
    return ({'적은 칸':len(book)} if note else {})|{n:100*st.mean(ask(a,g)==true(n,a,g) for a,g in Z) for n,Z in sets.items() if Z}
NAMES=('들음','옛것만 겪음','한 번도 안 겪음','안 바뀐 칸','예외','적은 칸')
def show(R): return ' | '.join(f'{n} {st.mean(r[n] for r in R if n in r):.1f}' for n in NAMES if any(n in r for r in R))
if __name__=='__main__':
    os.environ['OMP_NUM_THREADS']='1'
    with ProcessPoolExecutor(2) as ex:
        for W,n in (((32,8,2,2,1,.5,0),40),((512,16,4,4,4,.2,.05),8),((512,16,16,4,4,.2,.05),8)):
            print(f'== 단서{W[0]} 맥락{W[1]} 무리{W[2]} 값{W[3]} 들은 몫 {W[5]}',flush=True)
            for rp in (('book',) if sys.argv[1:] else ('all','last','new')):
                H=[((D,eta,a,b,'new',1) if rp=='book' else (D,eta,a,b,rp)) for D in (64,) for eta in ((.02,.05,.1) if W[0] < 100 else (.001,.003,.01,.03)) for a in ((3,10,30) if W[0] < 100 else (1,3,10,30)) for b in ((1,3,10,30) if W[0] < 100 else (3,10,30))]; J=[(1430100+s,W,h) for h in H for s in range(2)]; X=list(ex.map(go,J,chunksize=2)); sc=[st.mean(st.mean(v for k,v in r.items() if k!='적은 칸') for r in X[2*i:2*i+2]) for i in range(len(H))]; h=H[int(np.argmax(sc))]
                print('  ',rp,h,show(list(ex.map(go,[(1430000+s,W,h) for s in range(n)]))),flush=True)
