"""A world that gets harder while it is lived in: 4 groups, then 8, then 12, then only the last 4 are met again. Does the number of cells follow?"""
from grow import *
def life(j):
    s,c,k = j; r = random.Random(s*31+9); G = 8; f = {(q,g):event(r) for q in range(12) for g in range(G)}; A = 768; grp = [a//64 for a in range(A)]; m = Grow(A,G,s,**k); out = []
    for stage in (range(4),range(4,8),range(8,12),range(8,12)):
        P = [(a,g) for a in range(A) if grp[a] in stage for g in range(G) if r.random() < .6 for _ in range(r.randint(1,3))]; r.shuffle(P)
        for i,(a,g) in enumerate(P):
            m.live(a,g,event(r) if r.random() < c else f[grp[a],g])
            if (i+1)*4//len(P) != i*4//len(P): m.night()
        out.append((m.count()['굳은 세포'],m.count()['켜진 세포'],100*st.mean(m.read(a,g) == m.id.get(f[grp[a],g],-9) for a in range(256) for g in range(G))))
    return out
if __name__ == '__main__':
    for v,k in [('자람',{}),('막지 않음',dict(both=1,wakes=1,echo=1))]:
     print(v)
     for c in (0,.1,.3):
         with ProcessPoolExecutor(2) as ex: R = list(ex.map(life,[(s,c,k) for s in range(int(sys.argv[1]),int(sys.argv[1])+int(sys.argv[2]))]))
         print(f'우연 {c:.0%}: 참 무리 4 → 8 → 12 → 12 | 굳은 세포',' → '.join(f'{st.mean(r[i][0] for r in R):.1f}' for i in range(4)),'| 켜진',' → '.join(f'{st.mean(r[i][1] for r in R):.0f}' for i in range(4)),'| 첫 네 무리의 기억',' → '.join(f'{st.mean(r[i][2] for r in R):.1f}' for i in range(4)))
