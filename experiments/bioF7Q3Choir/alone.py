"""A cue comes long before the rest of its group. Its lines call in vain and grow quiet. When the others come at last, does it find them, without living anything again?"""
from choir import *
def alone(j):
    s,k,wait = j; r = random.Random(s*17+3); G = 8; Q = 12; f = {(q,g):event(r) for q in range(Q) for g in range(G)}; A = 512+8*41; grp = [a//128 if a < 512 else 4+(a-512)//41 for a in range(A)]; early = [512+41*i for i in range(8)]; late = [a for a in range(512,A) if a not in early]; m = Tissue(A,G,s,**k); some = {a:r.sample(range(G),5) for a in range(A)}      # eight groups, one cue of each comes first and lives each thing once
    def live(C,n): P = [(a,g) for a in C for g in some[a] for _ in range(n)]; r.shuffle(P); drive(m,[(a,g,f[grp[a],g],None) for a,g in P],random.Random(s),naps=3)
    live(list(range(512)),2); live(early,1); [m.nap(1) for _ in range(wait)]; live(late,2); [m.nap(1) for _ in range(3)]
    ok = lambda C: 100*st.mean(m.read(a,g) == {(f[grp[a],g][0],str(f[grp[a],g][1]),str(f[grp[a],g][2]))} for a in C for g in range(G) if g not in some[a])
    return ok(early),ok(late),m.count()['굳음']
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2])
    for w in (0,5,10,20):
        for v,k in [('차례대로',dict(crowd=0)),('더함 16',{})]:
            for E in (1,):
                with ProcessPoolExecutor(2) as ex: R = list(ex.map(alone,[(s,k,w) for s in range(lo,lo+N)])); print(f'밤 {w:2d}번 기다림 {v:9s} 먼저 온 단서의 새 조합 {st.mean(r[0] for r in R):5.1f} 나중 온 단서 {st.mean(r[1] for r in R):5.1f} 굳은 세포 {st.mean(r[2] for r in R):.1f} (참 12)',flush=True)
