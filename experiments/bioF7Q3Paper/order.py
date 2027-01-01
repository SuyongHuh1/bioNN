"""조건 4. b가 물음의 상황에서 u와 v를 한 번씩, a는 그 사이에 v를 겪는다. 기록의 내용은 같고 b의 순서만 다르다. python3 order.py 첫시드 짜임수 되풀이"""
import sys; A=sys.argv[1:]; sys.argv=['x']; from ai import *
def one4(j):
    c,dev,rep=j; r=np.random.default_rng(c*13+5); n=8; x=r.integers(0,V,n); v=int(r.integers(V)); u=int((v+r.integers(1,V))%V); e=[(b,g,int(x[g])) for b in (0,1) for g in range(n) for _ in range(3)]; e=[e[i] for i in r.permutation(len(e))]; o=[]
    for s in range(rep):
        m0=jn.Join(2,n+1,c*1000+s+1,dev,**J2).live(e,8).live([],12); z=[]
        for late in (u,v):
            m=m0.copy(s*2+1)
            for ep in ([(1,n,u+v-late)],[(0,n,v)],[(1,n,late)]): m.live(ep,1).live([],4)
            E=told(dict(Q=[(0,n)]),m)[0]; E=E[:,0]+KAP*E[:,1]; z.append(E[u]-E[v])
        o.append(z)
    return np.array(o).mean(0)
if __name__=='__main__':
    lo,N,rep=map(int,A)
    for k,d in DV.items():
        with ProcessPoolExecutor(os.cpu_count()) as ex: R=np.array(list(ex.map(one4,[(lo+i,d,rep) for i in range(N)])))
        q=R[:,0]-R[:,1]; print(f"Q3-Join{k:9s} u가 나중 {R[:,0].mean():+.2f}, v가 나중 {R[:,1].mean():+.2f} | 차이 {ci_(q)} | 방향이 맞은 짜임 {(q>0).sum()}/{N}",flush=True)
