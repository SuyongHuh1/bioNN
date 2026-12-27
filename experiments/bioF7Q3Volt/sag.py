"""How much may one line sag? rho = output resistance of a branch's driver / on-resistance of one contact; L = most contacts a branch carries when nothing is bundled."""
from run import *
def one(job):
    A,K,width,rho,seed = job; X = world(seed,A,8,K,.6,'rule'); T = X['truth']; top = max(Counter((X['grp'][int(a)],g) for a,g in X['times']).values()); m = Local(A,8,width,seed,rho=rho); live([m],X,seed,lambda i: m.nap(1)); m.nap(1); un = [x for x in T if x not in X['times']]
    return top, 100*sum(m.read(*x) == {T[x]} for x in un)/len(un), len(m.look()[0])/len(X['times'])
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2])
    with ProcessPoolExecutor(2) as ex:
        for A,K,width in [(256,4,32),(1024,4,64),(1024,16,64),(1024,64,64)]:
            out = []; L0 = None
            for z in ([float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else (0,.1,.2,.33,.5,.75,1,1.5,2,3)):
                L0 = L0 or max(Counter((world(lo,A,8,K,.6,'rule')['grp'][int(a)],g) for a,g in world(lo,A,8,K,.6,'rule')['times']).values()); R = list(ex.map(one,[(A,K,width,z/L0,s) for s in range(lo,lo+N)])); out.append(f"{z}: {st.mean(r[1] for r in R):.0f}% ({st.mean(r[2] for r in R):.2f})")
            print(f'단서 {A}, 무리 {K}, L {L0} | 강하×L → 새 조합 (경험당 접점) |',' | '.join(out),flush=True)
