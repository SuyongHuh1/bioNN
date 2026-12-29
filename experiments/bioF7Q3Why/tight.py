"""The same cell with a tighter door and more rest, paired with today's, world by world. python3 tight.py first train test"""
import os, sys, json, re; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Work')); from world import *; from concurrent.futures import ProcessPoolExecutor
S = {'지금':dict(fair=1,rest=20),'조임':dict(fair=1,rest=20,even=1),'쉼 100':dict(fair=1,rest=100),'조임, 쉼 100':dict(fair=1,rest=100,even=1)}; E_ = ' 흔적의 때까지'; W_ = {'1536/48':dict(A=1536,K=48),'768/24':dict(A=768,K=24),'1536/12':dict(A=1536),'384/12':dict(A=384),'96/12':{},**{n:dict(name=n) for n in ('mushroom','soybean','optdigits','zoo')}}
def by(T, a, b): W = np.unique(T[a]['w']); return 100*np.array([T[a]['ok'][T[a]['w'] == w].mean()-T[b]['ok'][T[b]['w'] == w].mean() for w in W])
def ci(D): r = np.random.default_rng(0); q = np.percentile(np.mean([d[r.integers(0,len(d),(4000,len(d)))].mean(1) for d in D],0),[2.5,97.5]); return f'{np.mean([d.mean() for d in D]):+.1f} [{q[0]:+.1f}, {q[1]:+.1f}]'
if __name__ == '__main__':
    lo,a,b = map(int,sys.argv[1:4]); X = {}
    for w,wk in W_.items():
        with ProcessPoolExecutor(os.cpu_count()) as ex: R = list(ex.map(job,[(lo+i,wk,S) for i in range(a+b)]))
        print('==',w,flush=True); T = X[w] = table(R,a,names=['기억 없음','검색, 모두와 견줌']+[n+E_ for n in S]); print('비트/경험',{n:round(float(np.mean([x['일'][n][3] for x in R])),1) for n in S})
        for n in list(S)[1:]: print(f'{n} − 지금',ci([by(T,n+E_,'지금'+E_)]),flush=True)
    for n in list(S)[1:]: print('실제 자료 넷 |',n,'− 지금',ci([by(X[w],n+E_,'지금'+E_) for w in ('mushroom','soybean','optdigits','zoo')]))
