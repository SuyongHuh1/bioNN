import sys,json; from try_ import *
if __name__=='__main__':
    lo,a,b=map(int,sys.argv[1:4]); S={'지금':dict(fair=1,rest=20)}; import io,contextlib
    for c in (.5,.25,.125):
        with ProcessPoolExecutor(os.cpu_count()) as ex: R=list(ex.map(job,[(lo+i,dict(A=1536,K=12,G=32,lived=c),S) for i in range(a+b)]))
        N=['기억 없음','검색, 모두와 견줌','지금'+E_]
        with contextlib.redirect_stdout(io.StringIO()): T=table(R,a,names=N)
        U=lambda n,k: 100*T[n]['ok'][T[n]['c']==k].mean()
        def d(k):
            w=np.unique(T[N[1]]['w']); x=np.array([100*(T[N[2]]['ok'][(T[N[2]]['w']==i)&((T[N[2]]['c']==k)|(k=='all'))].mean()-T[N[1]]['ok'][(T[N[1]]['w']==i)&((T[N[1]]['c']==k)|(k=='all'))].mean()) for i in w]); return '%+.1f ± %.1f'%(x.mean(),2*x.std(ddof=1)/len(x)**.5)
        print('c',c,{n:round(100*T[n]['ok'].mean(),1) for n in N},'차이',d('all'),'| 안 겪음',[round(U(n,'안 겪음'),1) for n in N],d('안 겪음'),'| 일(검색,회로) 묻기',[round(np.mean([x['일'][k][2] for x in R])) for k in ('검색, 모두와 견줌','지금')],flush=True)
