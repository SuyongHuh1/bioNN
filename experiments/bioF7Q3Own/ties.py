"""How do the lines tie up over a life? Same face, other face, and the answers, for several settings."""
from shape import *
def t(j):
    w,k,s = j; x = make(s,w); m = Local(x['A'],x['G'],x['width'],s,**{**NEW,**k}); out = []; nap = m.nap
    G = x['G']; H = G//2; off = [(a,b) for a in range(G) for b in range(G) if a != b]
    def look(z=1): nap(z); S = m.sheet() >= .5; out.append((100*np.mean([S[p] for p in off if (p[0] < H) == (p[1] < H)]),100*np.mean([S[p] for p in off if (p[0] < H) != (p[1] < H)])))
    m.nap = look; drive(m,x['ep'],random.Random(s*7+2),**x['kw']); return out,100*st.mean(m.read(a,g_) == {(e[0],str(e[1]),str(e[2]))} for (a,g_),e in x['new'])
if __name__ == '__main__':
    V = eval(sys.argv[1])
    for n,w in (('K4',dict(faces=1)),('K4x4',dict(faces=1,often=4)),('K4 밤20',dict(faces=1,naps=20)),('K3 1024',dict(faces=1,K=3,A=1024)),('우연20',dict(chance=.2)),('우연30x2',dict(chance=.3,often=2))):
        for v,k in V:
            with ProcessPoolExecutor(2) as ex: R = list(ex.map(t,[(w,k,s) for s in range(4)]))
            L_ = [tuple(st.mean(r[0][i][c] for r in R) for c in (0,1)) for i in range(len(R[0][0]))]; L_ = L_ if len(L_) < 8 else L_[::4]+L_[-1:]; print(f'{n:9s}{v:12s} 맞음 {st.mean(r[1] for r in R):5.1f} | 밤마다 같은 얼굴/다른 얼굴 이어짐: '+' '.join(f'{a:.0f}/{b:.0f}' for a,b in L_),flush=True)
