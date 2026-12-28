"""Where the points are lost on real tables: in the groups, or in listening to one voice only? Labels hidden for the last 30% of the rows. No knob of the circuit is changed except where the line says so."""
from tests import *
def tied(m, A): 
    q = (C.c_int*64)(); w = (C.c_float*64)(); broad.M_.ties.argtypes = [C.c_void_p,C.c_int,C.c_void_p,C.c_void_p]; return [{q[i]:w[i] for i in range(broad.M_.ties(m.m.m,a,q,w))} for a in range(A)]
def look(n, s, on=False, **k):
    X,V = table(n,s) if n != 'mnist' else (lambda z: (np.column_stack(z),[2]*196+[10]))(mnist(s,1000)); A,G = X.shape; K = int(.7*A); y = X[:,-1]; use = lambda a,g: g == G-1 or not on or X[a,g] > 0
    m = Mem(A,G,s,**k); m.live(mix([(a,g,int(X[a,g])) for a in range(K) for g in range(G) if use(a,g)],s),8); m.live([],2); m.live(mix([(a,g,int(X[a,g])) for a in range(K,A) for g in range(G-1) if use(a,g)],s+1),4); m.live([],2)
    T = tied(m,A); own = np.array([max(t,key=t.get) if t else -1 for t in T]); p = ask(m,[(a,G-1) for a in range(K,A)]); t = y[K:]; by = {c:Counter(y[:K][own[:K]==c]) for c in set(own)}
    one_ = [by[c].most_common(1)[0][0] if by[c] else -1 for c in own[K:]]      # the best tied cell, answered by its members' labels
    all_ = []
    for a in range(K,A):
        v = Counter(); [v.update({l:w*c/sum(by[q].values()) for l,c in by[q].items()}) for q,w in T[a].items() if by.get(q)]; all_.append(v.most_common(1)[0][0] if v else -1)
    big = Counter(own[:K]).most_common(1)[0][1]/K; pure = sum(b.most_common(1)[0][1] for b in by.values() if b)/K
    print(f"{n:12s} {'켜진 점만' if on else '모두':6s} {str(k):22s} 회로 {P100(p==t):5.1f} 침묵 {P100(p<0):5.1f} | 제 세포의 구성원에게 물으면 {P100(np.array(one_)==t):5.1f} 든 세포 모두에게 {P100(np.array(all_)==t):5.1f} | 세포 {m.m.count()['굳음']:.0f} 가장 큰 세포의 몫 {100*big:.0f}% 순도 {100*pure:.0f}% 단서당 세포 {np.mean([len(t) for t in T]):.1f}",flush=True)
if __name__ == '__main__':
    s = int(sys.argv[1])
    for n in ('soybean','mushroom','optdigits','mnist'):
        look(n,s)
        if n in ('optdigits','mnist'): look(n,s,True)
    for k in (dict(even=1),dict(pair=4),dict(pair=8)): look('soybean',s,**k); look('optdigits',s,**k); look('optdigits',s,True,**k)
