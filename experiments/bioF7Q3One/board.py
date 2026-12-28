from exams import *
def job(j): f,a = j; return globals()[f](a)
def board(V, S=(0,1,2)):
    J=[]; 
    for v,k in V:
        J += [('key',(w,k,s)) for w in KEY.values() for s in S]+[('lie',(s,.3,r,k)) for r in ('rule','none') for s in S]+[('turn',(s,512,k)) for s in S]+[('odd',(s,k)) for s in S]+[('bundle',(s,1024,8,4,'rule',0,k)) for s in S]+[('core2',(s,*c,k)) for c in ((0,0,0,0),(2,0,0,0),(2,2,0,0),(2,0,.5,.1)) for s in S]
    n=len(J)//len(V); L=len(S)
    with ProcessPoolExecutor(2) as ex:
        it=ex.map(job,J)
        for v,k in V:
            R=[next(it) for _ in range(n)]; G=[R[i:i+L] for i in range(0,n,L)]; m=lambda g,c: st.mean(r[c] for r in g); q=len(KEY)
            print(f"{v:14s} 새/겪",*[f"{m(g,'new'):.0f}/{m(g,'seen'):.0f}" for g in G[:q]],'| 거짓',*[f"{m(g,0):.0f}" for g in G[q:q+2]],'| 바뀜',f"{m(G[q+2],0):.0f}",'| 예외',*[f"{m(G[q+3],c):.0f}" for c in range(5)],'| 묶음',*[f"{c} {m(G[q+4],c):.1f}" for c in ('bits','index','seen','new','lived','rel')],'| 전달',*['/'.join(f"{m(g,c):.0f}" for c in range(4)) for g in G[q+5:]],flush=True)
if __name__=='__main__':
    board(eval(sys.argv[1]))
