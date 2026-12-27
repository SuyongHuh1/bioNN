"""Same tiny reader as Q3-Out. The memory hands over labelled news; it does not decide."""
import sys
from pathlib import Path
from bundle import *
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'bioF7Q3Out'))
from out import *
def read_bundle(m, a, g, label=True):
    """Walks only along contacts, both ways. What the bundle keeps for the cue counts as the cue's own contact."""
    C = defaultdict(lambda:[0,0,0,0,0]); tell = lambda k: C[k[1],m.cells[k[0]]['b'],m.cells[k[0]]['y']]
    for k in m._of(a,g):
        e = tell(k); h = m.str[k]; r = h[0]/h[1]
        if r > e[0]: e[0],e[1] = r,h[1]
    b = m.bun.get(a); q = b[0] if b and 2*b[1] > b[2] else None; S = {(k[0],k[1]) for k in m.by[a] if m.sure(k)}
    if q: S |= {pd for pd,z in m.out(q).items() if z in m.met[a]}
    hit = Counter(x for p,d in sorted(S) for e,x in sorted(m.cells[p]['a']) if e == d and x != a and x != q and m.sure((p,d,x)))
    if q: hit[q] = max(b[1] if b[1] < len(S) else len(S), 1)
    far = Counter(hit)
    for x,o in hit.items():                                              # bundle -> back to its members -> what only they know
        for y in m.mem.get(x,()) if x[0] == 'Q' else ():
            if y != a: far[y] = max(far[y],o)
    for x,o in sorted(far.items()):
        for k in m._of(x,g):
            if not m.sure(k): continue
            h = m.str[k]; e = tell(k)
            if x == q and (g in m.met[a] or not label):
                r = h[0]/h[1]*b[1]/b[2]
                if r > e[0]: e[0],e[1] = r,b[2]                          # met before, now kept by the bundle: still "direct"
            else: n = h[0] if x[0] == 'Q' else 1; e[2] += o*n; e[3] += n; e[4] = max(e[4],o)
    return C
def job(j):
    seed,frac,n = j; truth, seen, kind, times, r = world(seed,frac); G = Gather((7,21),(n,n),0,seed,32); B = Bundle((7,21),(n,n),0,seed,32); t = Table2((7,21),(n,n),0,seed)
    live([G,B,t],truth,times,r,n); B.rest(3,seed); fade(B); D = {k:[] for k in ('Gather','묶음','묶음, 이름표 없음','색인 표')}; D['bad'] = len(audit_bundle(B))
    for p in truth:
        for k,C in (('Gather',read_cells(G,*p)[0]),('묶음',read_bundle(B,*p)),('묶음, 이름표 없음',read_bundle(B,*p,False)),('색인 표',read_table(t,*p,2)[0])):
            keys,F = feats(C,'all'); D[k].append((kind[p],F,keys.index(truth[p]) if truth[p] in keys else -1,0))
    return D
if __name__ == '__main__':
    a,b,c,d = map(int,sys.argv[1:])
    with ProcessPoolExecutor(2) as ex:
        for frac,n in [(.6,1),(.35,1),(.6,2)]:
            R,T = list(ex.map(job,[(s,frac,n) for s in range(a,b)])), list(ex.map(job,[(s,frac,n) for s in range(c,d)])); S = {}; print(f'== 겪은 비율 {frac}, 흔들림 ±{n}, 검수 실패 {sum(x["bad"] for x in R+T)}')
            for k in ('Gather','묶음','묶음, 이름표 없음','색인 표'):
                w = train([x for D in R for x in D[k]]); C = Counter(); S[k] = []
                for D in T:
                    q = 0
                    for kd,F,t,_ in D[k]:
                        z = np.append(F@w[:9],w[9]); i = int(z.argmax()); C[kd] += 1
                        if i < len(F): C[kd,i == t] += 1; q += 1 if i == t else -1
                    S[k].append(100*q/len(D[k]))
                print(f'{k:12s}', ' '.join(f'{kd} {100*C[kd,True]/C[kd]:.1f}/{100*C[kd,False]/C[kd]:.1f}' for kd in ('seen','rule','norule','new cue')), f'| 점수 {st.mean(S[k]):.1f}')
            for x,y in (('묶음','Gather'),('묶음','색인 표'),('묶음','묶음, 이름표 없음')): q = [i-j for i,j in zip(S[x],S[y])]; print(f'   {x} - {y}: {st.mean(q):+.2f} ± {st.stdev(q)/len(q)**.5:.2f}')
