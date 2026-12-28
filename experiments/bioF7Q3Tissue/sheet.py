"""Where on the sheet do the cells come up? Groups 4, then 8, then 12, then 12 with nothing new."""
from tissue import *
def life(j):
    s,c = j; r = random.Random(s*31+9); G = 8; f = {(q,g):event(r) for q in range(12) for g in range(G)}; A = 768; m = Tissue(A,G,s); out = []
    for stage in (range(4),range(4,8),range(8,12),range(8,12)):
        P = [(a,g) for a in range(A) if a//64 in stage for g in range(G) if r.random() < .6 for _ in range(r.randint(1,3))]; r.shuffle(P); drive(m,[(a,g,event(r) if r.random() < c else f[a//64,g],None) for a,g in P],random.Random(s+len(out)))
        M = m.map(); ys,xs = np.nonzero(M > 1); h = m.k['side']//2; out.append((int((M > 1).sum()),int((M > 0).sum()),float(np.max(np.hypot(ys-h,xs-h))),100*st.mean(m.read(a,g) == {(f[a//64,g][0],str(f[a//64,g][1]),str(f[a//64,g][2]))} for a in range(256) for g in range(G)),M))
    return out
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2])
    for c in (0,.3):
        with ProcessPoolExecutor(2) as ex: R = list(ex.map(life,[(s,c) for s in range(lo,lo+N)]))
        print(f'우연 {c:.0%} | 참 4 → 8 → 12 → 12 | 굳은 세포',*[f'{st.mean(r[i][0] for r in R):.1f}' for i in range(4)],'| 켜진',*[f'{st.mean(r[i][1] for r in R):.0f}' for i in range(4)],'| 가장 먼 세포까지',*[f'{st.mean(r[i][2] for r in R):.1f}' for i in range(4)],'| 첫 네 무리의 기억',*[f'{st.mean(r[i][3] for r in R):.1f}' for i in range(4)])
        for i in (0,1,2): M = R[0][i][4]; h = len(M)//2; w = 7; print(f'  시드 {lo}, {i+1}단계 (■ 굳음, · 어림)'); [print('   ',''.join('■' if v > 1 else '·' if v else ' ' for v in row[h-w:h+w+1])) for row in M[h-w:h+w+1] if row[h-w:h+w+1].any()]
