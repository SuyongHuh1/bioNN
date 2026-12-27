"""Same tests as Q3-Scale, now with bundle cells. Everyone rests the same way before being weighed."""
import sys, time, copy, statistics as st
from concurrent.futures import ProcessPoolExecutor
from bundle import *
from scale import lg, sure_core, sure_tab, squeeze
from world import world, live
def spectrum(X):
    if not X.any(): return np.zeros(1)
    Q = (X@X.T if X.shape[0] <= X.shape[1] else X.T@X).astype(float); return np.clip(np.linalg.eigvalsh(Q)[::-1],0,None)
def eff(w): e = w/w.sum() if w.sum() else np.ones(1); e = e[e>0]; return float(np.exp(-(e*np.log(e)).sum()))
def weigh(m, R, M, Ga, has, own, gam, F, Qs, ia, ctx):
    """Later circuits let strength decide who is first (they have a lag): own rows that are slower than the bundle are blanked."""
    if not getattr(m,'order',False) or not Qs: return R, has
    O = np.full(has.shape,1e9); V = np.full((len(Qs),has.shape[1]),1e9); B = np.full((has.shape[0],len(Qs)),1e9); lag = lambda h: m.lag(h[0])
    for k,h in m.str.items():
        if not m.sure(k): continue
        g = int(m.cells[k[0]]['g'][k[1]])
        if k[2][0] == 'Q': V[Qs[k[2]],g] = min(V[Qs[k[2]],g],lag(h))
        else: O[ia[k[2]],g] = min(O[ia[k[2]],g],lag(h))
    for a,b in m.bun.items(): B[ia[a],Qs[b[0]]] = m.lag(b[1])
    late = has & (O > (B[:,:,None]+V[None]).min(1)); R = R*~late[:,ctx]; return R, has & ~late
def one(job):
    seed,A,G,K,frac,rule,width,exc = job; W = world(seed,A,G,K,frac,rule,exc=exc); T = W['truth']; t0 = time.time()
    while True:
        o = Gather((7,21),(1,1),0,seed,width); t = Seen((7,21),(1,1),0,seed); live([o,t],W,seed); ST = sure_tab(t)
        if len(ST-sure_core(o)) <= .01*len(ST) or width >= 4096: break
        width *= 2
    m = Bundle((7,21),(1,1),0,seed,width); bad = []; live([m],W,seed,lambda i: bad.extend(audit_bundle(m)))
    before = {p: m.read(*p) for p in W['times']}; nb = len(m.str)
    m.rest(3,seed); [fade(x) for x in (m,o)]; fade_table(t); bad += audit_bundle(m,t)
    own = {(k[2],m.cells[k[0]]['g'][k[1]],k[1],m.cells[k[0]]['b'],m.cells[k[0]]['y']) for k in m.str if k[2][0] != 'Q' and m.sure(k)}
    # --- one by one reading must equal the matrices: met * (members x bundle contacts), overruled by own contacts
    F = {}; col = lambda f: F.setdefault(f,len(F)); Qs = {q:i for i,q in enumerate(sorted(m.mem))}; cues = sorted(m.met,key=int); ia = {a:i for i,a in enumerate(cues)}
    for x in own: col(x[1:])
    gam = [(Qs[k[2]],col((m.cells[k[0]]['g'][k[1]],k[1],m.cells[k[0]]['b'],m.cells[k[0]]['y']))) for k in sorted(m.str) if k[2][0] == 'Q' and m.sure(k)]
    M = np.zeros((len(cues),max(1,len(Qs))),np.float32); Ga = np.zeros((max(1,len(Qs)),len(F)),np.float32); R = np.zeros((len(cues),len(F)),np.float32)
    for a,b in m.bun.items():
        if 2*b[1] > b[2]: M[ia[a],Qs[b[0]]] = 1
    for i,j in gam: Ga[i,j] = 1
    for x in own: R[ia[x[0]],F[x[1:]]] = 1
    ctx = np.array([int(f[0]) for f in F]); has = np.zeros((len(cues),G),bool); r,c = np.nonzero(R); has[r,ctx[c]] = True; R,has = weigh(m,R,M,Ga,has,own,gam,F,Qs,ia,ctx); full = np.maximum(R,(M@Ga)*~has[:,ctx]); inv = list(F); rr = random.Random(seed)
    for a in rr.sample(cues,min(60,len(cues))):
        for g in rr.sample(range(G),min(16,G)):
            if {inv[j][1:] for j in np.flatnonzero(full[ia[a]]*(ctx == g))} != m.read(a,str(g)): bad.append('matrix != reading')
    w0 = spectrum(full*np.array([[str(g) in m.met[a] for g in range(G)] for a in cues])[:,ctx]); wr = spectrum(R); sh = R.copy(); nr = np.random.default_rng(seed); r,c = np.nonzero(R); sh[:] = 0; sh[r,nr.permutation(c)] = 1; ws = spectrum(sh)
    top = lambda w: float(w[:K].sum()/max(w.sum(),1e-9)); grp = W['grp']; pure = sum(Counter(grp[int(a)] for a in v).most_common(1)[0][1] for v in m.mem.values())/max(1,len(m.bun)) if W['cut'] == A else float('nan')
    # --- weigh
    n, nd, nq = len(o.str), sum(k[2][0] != 'Q' for k in m.str), sum(k[2][0] == 'Q' for k in m.str); la,lG,lP,lQ = lg(A),lg(G),lg(16*width),lg(len(m.mem)); N = len(W['times'])
    cells = lambda x: sum(7+lG*len(c['g']) for c in x.cells.values()); TE = {(a,g,*k) for (a,g),D in t.tab.items() for k in D}; nt = len(TE); fu = len({x[1:] for x in TE})
    ST2 = sure_tab(t); B,con,rest_ = squeeze(ST2); Fc = len({x[1:] for x in ST2}); gc = sum(map(len,con.values()))
    bits = dict(gather=n*(lP+7+la)+A*lg(n)+cells(o)+len(o.cells)*lg(n), csr=nt*(lg(fu)+6)+A*lg(nt)+nt*la+fu*(lg(nt)+lG+8),
        bundle=nd*(lP+7+la)+A*lg(nd)+nq*(lP+7+lQ)+len(m.mem)*lg(nq)+len(m.bun)*(lQ+6+la)+A*G+cells(m)+len(m.cells)*lg(nd+nq),
        packed=A*(lg(len(con))+6+lg(len(rest_)))+gc*(lg(Fc)+6)+len(con)*lg(gc)+len(rest_)*(lg(Fc)+7)+Fc*(lG+8)+A*G,
        board=16*width*(12*(A+len(m.mem))+2*G+7)+A*len(m.mem)*6+A*G)
    go = lambda a,g: {(d,b,y) for d,_,b,y in o.spikes(a,g)}; gt = lambda a,g: {k for k,e in t.tab[a,g].items() if 2*e[0] > e[1]}; P = list(W['times']); right = [p for p in P if go(*p) == {T[p]}]
    un = [p for p in T if p not in W['times'] and p[0] in m.met]; h = [m.read(*p) for p in un]; pc = lambda x,y: 100*x/max(1,y)
    return dict(n=N, bad=len(bad), why=bad[:2], width=width, ok=dict(회로=pc(sum(m.read(*p) == {T[p]} for p in P),N), 쉬기전=pc(sum(before[p] == {T[p]} for p in P),N), Gather=pc(len(right),N), 표=pc(sum(gt(*p) == {T[p]} for p in P),N)), keep=pc(sum(m.read(*p) == {T[p]} for p in right),len(right)),
        new=(pc(sum(x == {T[p]} for x,p in zip(h,un)),len(un)), pc(sum(bool(x) and x != {T[p]} for x,p in zip(h,un)),len(un))), con=dict(Gather=n,쉬기전=nb,직접=nd,묶음=nq,구성원=len(m.bun)), q=len(m.mem), pure=100*pure, bits=bits,
        alg=dict(X차원=eff(w0), 묶음행렬차원=int(np.linalg.matrix_rank(M@Ga)) if len(Qs) else 0, 나머지차원=eff(wr), X위쪽K=100*top(w0), 나머지위쪽K=100*top(wr), 섞은나머지=100*top(ws)), sec=time.time()-t0)
AX = lambda L: L
PLAN = [('단서 늘리기, 무리 4', [(A,8,4,.6,'rule',32,0) for A in (64,256,1024,4096)]), ('단서 늘리기, 무리도 함께', [(A,8,A//16,.6,'rule',32,0) for A in (256,1024,4096)]), ('단서 늘리기, 규칙 없음', [(A,8,4,.6,'none',32,0) for A in (64,256,1024,4096)]),
        ('맥락 늘리기, 무리 4', [(64,G,4,.6,'rule',32,0) for G in (32,128,512)]), ('겪은 비율, 무리 4', [(1024,8,4,f,'rule',32,0) for f in (.3,.45,.75,.9)]), ('예외 비율, 무리 4', [(1024,8,4,.6,'rule',32,e) for e in (.05,.1,.2,.4)]), ('셋 가운데 하나는 규칙 없음', [(1023,8,4,.6,'mix',32,0)])]
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2]); pick = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else range(len(PLAN))
    with ProcessPoolExecutor(2) as ex:
        for i in pick:
            name,L = PLAN[i]; print('\n==', name); D = []
            for c in L:
                R = list(ex.map(one,[(s,*c) for s in range(lo,lo+N)])); D.append(R); M = lambda f: st.mean(f(x) for x in R); f1 = lambda k: ' '.join(f"{j} {M(lambda x:x[k][j]):.1f}" for j in R[0][k])
                print(f"단서 {c[0]} 맥락 {c[1]} 무리 {c[2] if c[4] != 'none' else '-'} 겪은 비율 {c[3]} 예외 {c[6]} | 경험 {M(lambda x:x['n']):.0f} | 검수 실패 {sum(x['bad'] for x in R)} {[x['why'] for x in R if x['why']][:1] or ''} | {M(lambda x:x['sec']):.0f}s")
                print('   겪은 것 정답:', f1('ok'), f"| Gather가 맞힌 것 가운데 지킨 것 {M(lambda x:x['keep']):.1f} | 새 조합 맞음/틀림 {M(lambda x:x['new'][0]):.1f}/{M(lambda x:x['new'][1]):.1f}")
                print('   접점:', f1('con'), f"| 묶음 세포 {M(lambda x:x['q']):.1f} 순도 {M(lambda x:x['pure']):.1f}"); print('   경험당 비트:', ' '.join(f"{k} {M(lambda x:x['bits'][k]/x['n']):.1f}" for k in R[0]['bits'])); print('   행렬:', f1('alg'), flush=True)
            if len(L) > 2 and i in (0,1,2,3): print('   늘어나는 지수:', ' '.join(f"{k} {st.mean(np.polyfit([np.log(d[j]['n']) for d in D],[np.log(d[j]['bits'][k]) for d in D],1)[0] for j in range(N)):.2f}" for k in D[0][0]['bits']))
