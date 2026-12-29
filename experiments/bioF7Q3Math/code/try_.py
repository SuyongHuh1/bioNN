import os, sys, json; from world import *; from concurrent.futures import ProcessPoolExecutor
E_ = ' 흔적의 때까지'; W_ = {'1536/48':dict(A=1536,K=48),'1536/12':dict(A=1536),**{n:dict(name=n) for n in ('mushroom','soybean','optdigits','zoo')}}
def by(T, a, b): W = np.unique(T[a]['w']); return 100*np.array([T[a]['ok'][T[a]['w'] == w].mean()-T[b]['ok'][T[b]['w'] == w].mean() for w in W])
def ci(D): r = np.random.default_rng(0); q = np.percentile(np.mean([d[r.integers(0,len(d),(4000,len(d)))].mean(1) for d in D],0),[2.5,97.5]); return f'{np.mean([d.mean() for d in D]):+.1f} [{q[0]:+.1f}, {q[1]:+.1f}]'
if __name__ == '__main__':
    S = json.loads(sys.argv[1]); lo,a,b = map(int,sys.argv[2:5]); X = {}; keep = sys.argv[5].split(',') if len(sys.argv) > 5 else list(W_); W_ = {w:W_[w] for w in keep}; import contextlib, io
    for w,wk in W_.items():
        with ProcessPoolExecutor(os.cpu_count()) as ex: R = list(ex.map(job,[(lo+i,wk,S) for i in range(a+b)]))
        with contextlib.redirect_stdout(io.StringIO()): T = X[w] = table(R,a,names=['검색, 모두와 견줌']+[n+E_ for n in S])
        print('==',w,'검색',round(100*T['검색, 모두와 견줌']['ok'].mean(),1),flush=True)
        for n in S: print(f"  {n:16s} {100*T[n+E_]['ok'].mean():.1f} ({ci([by(T,n+E_,'지금'+E_)])}) 비트 {np.mean([x['일'][n][3] for x in R]):.1f} | 통과한 묶음, 없음, 둘 이상, 1·2등 비슷, 되돌아온 답, 문턱 평균:",np.round(np.mean([x['문'+n] for x in R],0),2),flush=True)
    for n in S:
        for v in ('지금','쉼 100'):
            if v in S and n != v:
                if v != '지금': [print('  ',w,n,'−',v,ci([by(X[w],n+E_,v+E_)])) for w in W_]
                print('실제 자료 넷',n,'−',v,ci([by(X[w],n+E_,v+E_) for w in ('mushroom','soybean','optdigits','zoo') if w in W_])) if 'zoo' in W_ else ''
