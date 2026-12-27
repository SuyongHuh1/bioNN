"""What order of events comes out when nobody sets it? One cue is lit at a time and everything that fires is written down."""
from run import *
KIND = {1:'단서가 켜짐',2:'빈 묶음이 켜짐',3:'묶음이 켜짐',4:'묶음에 쌍이 이어짐',5:'묶음에 듦',6:'제 접점을 놓음',7:'옮김'}
def trace(m,a): o = (C.c_float*8000)(); n = L.trace(m.m,a,o,2000); return [(round(o[4*j],2),KIND[int(o[4*j+1])],int(o[4*j+2]),int(o[4*j+3])) for j in range(n)]
def stay(m,X,G):
    """For every bundle that is not its group's largest: what does it share with that one?"""
    o,w = m.look(); lit = defaultdict(dict)
    for x,s in zip(o,w):
        if x[0] >= m.A and s > 8: lit[int(x[0])-m.A][int(x[1])*2+int(x[2])] = int(x[3])
    B = m.bundles(); g = {q:X['grp'][min(v)] for q,v in B.items()}; big = {}; c = Counter()
    for q in sorted(B,key=lambda q:-len(B[q])): big.setdefault(g[q],q)
    for q in B:
        if big[g[q]] == q: continue
        S,Z = lit[q],lit[big[g[q]]]; same = len(S.keys()&Z.keys()); foe = sum(1 for b,x in Z.items() if b not in S and x in S.values()); c[f'구성원 {len(B[q]) if len(B[q]) < 4 else "4+"} | 쌍 {len(S)} 대 {len(Z)} | 겹침 {same} 어긋남 {foe}'] += 1
    return len(B),c.most_common(8)
if __name__ == '__main__':
    X = world(0,256,8,4,.6,'rule'); m = Local(256,8,32,0); n = [0]
    live([m],X,0,lambda i: n.__setitem__(0,n[0]+1)); T = Counter(); D = defaultdict(list)
    for r in range(3):
        for a in range(256):
            t = trace(m,a); s = []
            for x in t:
                if x[1] not in s: s.append(x[1]); D[x[1]].append(x[0])
            T[' → '.join(s) or '아무 일 없음'] += 1
            if r == 0 and len(s) >= 4 and not T['보기']: T['보기'] += 1; print('보기: 단서',a); [print('   %5.2f틱 %s %d %s'%(*x[:3],x[3] if x[3] else '')) for x in t[:16]]
    del T['보기']; print('저절로 나온 차례'); [print('  ',v,k) for k,v in T.most_common(12)]; print('처음 일어난 때(틱) 중앙값',{k:round(float(np.median(v)),1) for k,v in D.items()})
    for w in ('무리 64, 단서 1024','예외 10%'):
        A,G,K,f_,rule,width,exc = W[w]; X = world(0,A,G,K,f_,rule,exc=exc)
        for v in (0,1): m = Local(A,G,width,0,volt=v); live([m],X,0,lambda i: m.nap(1)); m.nap(1); print(w,'전압' if v else '차례표',*stay(m,X,G),m.ev())
