"""Four different flaws, the same collapse in the two-faced world. What does the circuit look like inside, and which bundles did it?"""
from worlds import *
L.brims.argtypes = [p,p]
def g(j):
    kn,s = j; x = make(s,dict(faces=1)); m = Local(x['A'],x['G'],x['width'],s,**{**NEW,**kn}); th = np.zeros(m.A+m.NQ,np.float32); L.brims(m.m,th.ctypes.data); big = []; nap = m.nap
    def nap2(k=1): nap(k); B = m.bundles(); q = max(B,key=lambda q:len(B[q])); big.append((len(B[q]),th[m.A+q]))
    m.nap = nap2; drive(m,x['ep'],random.Random(s*7+2),**x['kw']); hit = lambda P: 100*sum(m.read(*p) == {(e[0],str(e[1]),str(e[2]))} for p,e in P)/len(P); th_ = [v for _,v in big]
    return hit(x['seen']),hit(x['new']),[b for b,_ in big],round(float(th_[-1]))
if __name__ == '__main__':
    L.brims.argtypes = [p,p]
    lo,N = int(sys.argv[1]),int(sys.argv[2]); F = [('흠 없음',{}),('앞서 출발 48',dict(lead=48)),('문턱 편차 30%',dict(spread=.3)),('문턱 편차 50%',dict(spread=.5)),('어긋남 20%',dict(offs=.2)),('저항 0.3',dict(rho=.3))]; Z = [(n+t,{**k,**v}) for n,k in F for t,v in ((' · 제동 없음',dict(tire=0)),(' · 제동',{}))]
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(g,[(k,s) for _,k in Z for s in range(lo,lo+N)]))
    for i_,(n,_) in enumerate(Z): r = R[N*i_:N*i_+N]; print(f"{n:24s} 겪은 것 {st.mean(z[0] for z in r):5.1f} 새 조합 {st.mean(z[1] for z in r):5.1f} | 끝에 가장 큰 묶음 {st.mean(z[2][-1] for z in r):4.0f}명 (단서 512)",flush=True)
