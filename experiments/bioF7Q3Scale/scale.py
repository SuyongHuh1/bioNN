import sys, statistics as st, time
from math import ceil, log2
from concurrent.futures import ProcessPoolExecutor
from fast import *
from world import world, live
lg = lambda x: max(1, ceil(log2(max(2,x))))
def sure_core(m): return {(a,m.cells[p]['g'][d],d,m.cells[p]['b'],m.cells[p]['y']) for (p,d,a),h in m.str.items() if 2*h[0] > h[1]}
def sure_tab(t): return {(a,g,*k) for (a,g),D in t.tab.items() for k,e in D.items() if 2*e[0] > e[1]}

def squeeze(S, passes=3):
    """Cues whose sure contacts agree in two or more contexts, and mostly do not disagree, share one bundle.
    Whatever a cue has that its bundle lacks stays as its own contact, so nothing stored is lost."""
    own = defaultdict(dict)
    for a,g,d,b,y in sorted(S): own[a].setdefault(g,(d,b,y))
    B = {}; vote = defaultdict(lambda: defaultdict(Counter)); where = defaultdict(set)
    def put(a,q,s):
        for g,f in own[a].items():
            vote[q][g][f] += s
            if s > 0: where[g,f].add(q)
            elif vote[q][g][f] <= 0:
                del vote[q][g][f]; where[g,f].discard(q)
    new = 0
    for _ in range(passes):
        for a in sorted(own, key=int):
            if a in B: put(a,B[a],-1)
            c = Counter(q for g,f in own[a].items() for q in where[g,f]); best = None
            for q,o in sorted(c.items(), key=lambda x:(-x[1],x[0]))[:4]:
                dis = sum(1 for g in own[a] if vote[q][g] and max(vote[q][g].items(), key=lambda x:(x[1],x[0]))[0] != own[a][g])
                if o >= 2 and dis <= o//2: best = q; break
            if best is None: best = new; new += 1
            B[a] = best; put(a,best,1)
    con = {q: {g: max(v.items(), key=lambda x:(x[1],x[0]))[0] for g,v in vote[q].items() if v} for q in set(B.values())}
    rest = {x for x in S if con[B[x[0]]].get(x[1]) != x[2:]}
    many = defaultdict(set)
    for a,g,*f in S: many[a,g].add(tuple(f))
    hide = {(a,g) for a,g in many if con[B[a]].get(g) not in many[a,g]}      # one flag per own contact: ignore the bundle here
    back = rest | {(a,g,*con[B[a]][g]) for a,g in many if g in con[B[a]] and (a,g) not in hide}
    assert back == S, 'squeezed store does not give back what was stored'
    return B, con, rest

def algebra(S, W):
    """X = cues x sure futures. Reading forwards then back then forwards is X X' X, so sharing lives in its spectrum."""
    A = sorted({s[0] for s in S}, key=int); F = sorted({s[1:] for s in S}); ia = {a:i for i,a in enumerate(A)}; jf = {f:j for j,f in enumerate(F)}
    X = np.zeros((len(A),len(F)), np.float32)
    for s in S: X[ia[s[0]],jf[s[1:]]] = 1
    Q = (X@X.T if len(A) <= len(F) else X.T@X).astype(float); w,V = np.linalg.eigh(Q); w = np.clip(w[::-1],0,None); V = V[:,::-1]; e = w/w.sum(); K = W['K']
    out = dict(rows=len(A), cols=len(F), rank=int((w > 1e-6*w[0]).sum()), eff=float(np.exp(-(e[e>0]*np.log(e[e>0])).sum())), topK=100*float(e[:K].sum()), gap=float(w[K-1]/w[K]) if K < len(w) else 0)
    U = V[:,:K] if len(A) <= len(F) else (X@V[:,:K])/np.sqrt(np.maximum(w[:K],1e-9)); g = np.array([W['grp'][int(a)] for a in A]); Z = np.stack([(g==k)/max(1,(g==k).sum())**.5 for k in range(K)],1)
    out['align'] = 100*float((np.linalg.norm(Z.T@U)**2)/K) if W['cut'] == W['A'] else float('nan')   # 100 = top-K space is exactly the hidden groups
    return out, X, A, F
def identity(m, S, X, A, F, r):
    """The contact-by-contact walk must equal the matrix product exactly."""
    H = X@X.T; np.fill_diagonal(H,0); R = H@X; bad = 0; ia = {a:i for i,a in enumerate(A)}; sure = defaultdict(set); who = defaultdict(set)
    for (p,d,a),h in m.str.items():
        if 2*h[0] > h[1]: f = (m.cells[p]['g'][d],d,m.cells[p]['b'],m.cells[p]['y']); sure[a].add(f); who[f].add(a)
    for a in r.sample(A, min(40,len(A))):
        C = Counter()
        for f in sure[a]:
            for x in who[f]-{a}:
                for h in sure[x]: C[h] += 1
        bad += any(C[f] != R[ia[a],j] for j,f in enumerate(F))
    return bad

def one(job):
    seed,A,G,K,frac,rule,width,kind = job; W = world(seed,A,G,K,frac,rule); t0 = time.time()
    while True:
        m = (Gather if kind else Fast)((7,21),(1,1),0,seed,width); t = Seen((7,21),(1,1),0,seed); faults = []
        live([m,t], W, seed, lambda i: faults.extend(audit(m,t))); full = m.flow
        SC, ST = sure_core(m), sure_tab(t); lost = ST-SC
        if len(lost) <= .01*len(ST) or width >= 4096: break
        width *= 2                                                      # smallest doubling that loses at most 1%
    why = Counter()
    for a,g,d,b,y in lost:
        L = m.log[a,g,d,b,y]; why['자리 없음' if L['no room'] else '쓰기 충돌' if L['clash'] else '지워짐' if L['erased'] else '셈 차이'] += 1
    n, P, nc, nt = len(m.str), len(m.cells), len(SC), sum(map(len,t.tab.values())); fut = lambda S: len({s[1:] for s in S})
    la, lG, lP = lg(A), lg(G), lg(16*width); TE = {(a,g,*k) for (a,g),D in t.tab.items() for k in D}
    csr = lambda n,F,c: n*(lg(F)+c)+A*lg(n)+n*la+F*(lg(n)+lG+8)         # both directions, each future written once
    cells = sum(7+lG*len(c['g']) for c in m.cells.values())
    B, con, rest = squeeze(SC); gc = sum(map(len,con.values())); nq = len(con); Fc = fut(SC)
    al, X, rows, cols = algebra(SC, W); bad = identity(m, SC, X, rows, cols, random.Random(seed))
    T = W['truth']; al['false'] = 100*sum(T[x[0],x[1]] != x[2:] for x in SC)/nc; al['law'] = frac*(100-al['false']) if rule == 'rule' else float('nan')
    byc, byf = Counter(), Counter()
    for (p,d,a),h in m.str.items():
        if 2*h[0] > h[1]: byc[p,d] += 1
    for x in SC: byf[x[1:]] += 1
    al['kept'] = 100*sum(v*(v-1) for v in byc.values())/max(1,sum(v*(v-1) for v in byf.values()))        # relatedness that survives in cells
    ok = lambda S: 100*len({(a,g) for a,g,*f in S if tuple(f) == T[a,g] and (a,g) in W['times']})/len(W['times'])
    un = [p for p in T if p not in W['times'] and p[0] in B]; hit = [con[B[a]].get(g) for a,g in un]
    return dict(n=len(W['times']), width=width, faults=len(faults)+bad, core_ok=ok(SC), tab_ok=ok(ST), lost=100*len(lost)/len(ST), why=why, contacts=n, sure=nc, cells=P, futures=fut(TE), copies=n-len({(a,c['g'][d],d,c['b'],c['y']) for c in m.cells.values() for d,a in c['a']}),
        bits=dict(plain=nt*(la+lG+8+6), ptr=nt*(la+lG+14+2*lg(nt)), csr=csr(nt,fut(TE),6), core=n*(lP+1+6+la)+A*lg(n)+cells+P*lg(n), board=16*width*(2*A*6+2*G+7), csr0=csr(nc,Fc,0), fwd0=nc*lg(Fc)+A*lg(nc)+Fc*(lG+8), squeezed=A*(lg(nq)+lg(nc))+gc*lg(Fc)+nq*lg(gc)+len(rest)*(lg(Fc)+1)+Fc*(lG+8)),
        alg=al, bundles=nq, inside=gc, rest=len(rest), new_ok=100*sum(h == T[p] for h,p in zip(hit,un))/max(1,len(un)), new_bad=100*sum(h is not None and h != T[p] for h,p in zip(hit,un))/max(1,len(un)), sec=time.time()-t0)
PLAN = [('단서 늘리기, 무리 4', [(A,8,4,.6,'rule',32) for A in (64,256,1024,4096)]), ('단서 늘리기, 무리도 함께', [(A,8,A//16,.6,'rule',32) for A in (64,256,1024,4096)]),
        ('단서 늘리기, 규칙 없음', [(A,8,4,.6,'none',32) for A in (64,256,1024,4096)]), ('맥락 늘리기, 무리 4', [(64,G,4,.6,'rule',32) for G in (8,32,128,512)]),
        ('겪은 비율 바꾸기, 무리 4', [(1024,8,4,f,'rule',32) for f in (.3,.45,.6,.75,.9)])]
if __name__ == '__main__':
    lo,N = map(int,sys.argv[1:3]); kind = int(sys.argv[3])
    with ProcessPoolExecutor(2) as ex:
        for name,L in PLAN[int(sys.argv[4]) if len(sys.argv) > 4 else 0:]:
            print('\n==', name); D = []
            for c in L:
                R = list(ex.map(one, [(s,*c,kind) for s in range(lo,lo+N)])); M = lambda f: st.mean(f(x) for x in R); D.append(R); w = sum((x['why'] for x in R), Counter()); q = sum(w.values()) or 1
                print(f"[{c[3]:.2f}] 단서 {c[0]} 맥락 {c[1]} 무리 {c[2] if c[4]=='rule' else '-'} | 경험 {M(lambda x:x['n']):.0f} | 검수 실패 {sum(x['faults'] for x in R)} | 겪은 것 정답 회로 {M(lambda x:x['core_ok']):.1f} 표 {M(lambda x:x['tab_ok']):.1f} | 표에만 남은 것 {M(lambda x:x['lost']):.2f}% {({k:round(100*v/q) for k,v in w.most_common()})} | 폭 {sorted(x['width'] for x in R)[len(R)//2]} 쓰는 쌍 {M(lambda x:x['cells']):.0f} 서로 다른 뒤 {M(lambda x:x['futures']):.0f} 겹쳐 쓴 접점 {M(lambda x:x['copies']):.1f}")
                print('   경험당 비트: '+' '.join(f"{k} {M(lambda x:x['bits'][k]/x['n']):.1f}" for k in R[0]['bits']))
                print('   행렬: '+' '.join(f"{k} {M(lambda x:x['alg'][k]):.1f}" for k in R[0]['alg'])+f" | 묶음 {M(lambda x:x['bundles']):.0f} 묶음 속 {M(lambda x:x['inside']):.0f} 따로 {M(lambda x:x['rest']):.0f} | 처음 보는 조합 묶음이 가리킨 곳 {M(lambda x:x['new_ok']):.1f}/{M(lambda x:x['new_bad']):.1f} | {M(lambda x:x['sec']):.0f}s", flush=True)
            print('   늘어나는 지수: '+' '.join(f"{k} {st.mean(np.polyfit([np.log(d[i]['n']) for d in D],[np.log(d[i]['bits'][k]) for d in D],1)[0] for i in range(N)):.2f}" for k in D[0][0]['bits']))
