"""Inside: how much does each cell know, and do its members really belong by its own rule?"""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'bioF7Q3Bench')); import tests, mem; from odds import *; mem.H_ = O_; from tests import *
O_.says.argtypes = [C.c_void_p,C.c_int,C.c_void_p]
def see(n,part,o,s=0):
    put(o,part); X,V = table(n,s) if n != 'mnist' else (lambda z: (np.column_stack(z),0))(mnist(s,700)); X = X[:420] if n!='mnist' else X; A,G = X.shape; m = Mem(A,G,s); e = mix([(a,g,int(X[a,g])) for a in range(A) for g in range(G)],s); p = np.stack([np.bincount(X[:,g],minlength=X.max()+1)/A for g in range(G)]); y = X[:,-1]
    for stage in range(5):
        if stage < 4: m.live(e[stage*len(e)//4:(stage+1)*len(e)//4],2)
        else: m.live([],6)
        q = (C.c_int*64)(); w = (C.c_float*64)(); T = [[(q[i],w[i]) for i in range(O_.ties(m.m.m,a,q,w))] for a in range(A)]; size = Counter(c for t in T for c,_ in t); W = {}
        for c in size:
            b = (C.c_int*(6*G))(); O_.says(m.m.m,c,b); W[c] = np.array([m.back.get((g,(b[6*g+1],b[6*g+2])),-1) if b[6*g] == 7 else -1 for g in range(G)])
        k = []; 
        for a in range(A):
            for c,z in T[a]:
                f = W[c] >= 0
                if f.any(): h = (W[c]==X[a])&f; ee = p[np.arange(G),np.maximum(W[c],0)]*f; k.append(((2*(h.sum()-ee.sum())-(f&~h).sum()) > 0,(2*h.sum()-(f&~h).sum())>0,z))
        k = np.array(k); big = size.most_common(3); print(f"{n} {part} 단계 {stage}: 세포 {len(size)} 단서당 {np.mean([len(t) for t in T]):.1f} 큰 세포 {[(z,int((W[c]>=0).sum())) for c,z in big]} (구성원, 아는 맥락/{G}) | 평균 아는 맥락 {np.mean([(W[c]>=0).sum() for c in W]):.0f} | 가입 가운데 우연을 뺀 규칙에 맞는 것 {100*k[:,0].mean():.0f}% 옛 규칙 {100*k[:,1].mean():.0f}% | 그 세기 {k[k[:,0]==1,2].mean():.2f} / 안 맞는 것 {k[k[:,0]==0,2].mean():.2f}",flush=True)
for n in ('optdigits','mnist'):
    for part,o in ((0,0),(6,.02),(3,.02)): see(n,part,o)
