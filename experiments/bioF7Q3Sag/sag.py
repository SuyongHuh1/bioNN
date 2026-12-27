"""Weak line drivers. rho: driver resistance over one contact's resistance. A branch carrying n contacts sags to 1/(1+rho*n).
Two cues sharing m branches start a bundle only if m/(1+rho*n) > 1.5."""
from run import *
def life(job):
    """naps: rests spread over life. steps: cues come in this many waves. late: the same rests, all at the end."""
    A,G,K,width,rho,naps,steps,late,seed,kw = job; X = world(seed,A,G,K,.6,'rule'); T = X['truth']; m = Local(A,G,width,seed,rho=rho,**kw); peak = [0]; r = random.Random(seed); order = list(range(A)); r.shuffle(order); wave = {str(a):i*steps//A for i,a in enumerate(order)}; bad = []
    def rest(i):
        o,_ = m.look()
        if len(o): peak[0] = max(peak[0],int(np.unique(o[:,1]*2+o[:,2],return_counts=True)[1].max()))
        if not late: m.nap(1)
    for s in range(steps): live([m],dict(X,times={p:c for p,c in X['times'].items() if wave[p[0]] == s}),seed+s,rest,max(1,naps//steps-1))
    for _ in range(naps if late else 0): m.nap(1)
    m.nap(1); bad = audit(m); un = [x for x in T if x not in X['times']]; h = [m.read(*x) for x in un]; L0 = max(Counter((X['grp'][int(a)],g) for a,g in X['times']).values())
    B = m.bundles(); return dict(pure=100*sum(max(Counter(X['grp'][a] for a in v).values()) for v in B.values())/max(1,sum(map(len,B.values()))),L=L0,peak=peak[0],ok=100*sum(m.read(*x) == {T[x]} for x in X['times'])/len(X['times']),new=100*sum(a == {T[x]} for a,x in zip(h,un))/len(un),wrong=100*sum(bool(a) and a != {T[x]} for a,x in zip(h,un))/len(un),bad=len(bad),beat=m.ev()['밤에 켜짐']/A,**weigh(m,len(X['times'])))
def go(ex, name, jobs): R = list(ex.map(life,jobs)); f = lambda k: st.mean(x[k] for x in R); print(f"{name} | 검수 {sum(x['bad'] for x in R)} L {f('L'):.0f} 실제 최대 {f('peak'):.0f} | 정답 {f('ok'):.1f} 새 조합 {f('new'):.1f}/{f('wrong'):.1f} 비트 {f('비트'):.1f} 묶음 {f('묶음'):.0f} 순도 {f('pure'):.1f} 단서마다 밤에 {f('beat'):.0f}번 거부 {f('no'):.0f}%",flush=True); return R
def flow(job):
    """Cues drift in and out: each is met within a window of life (width = share of life), and a share 'stray' of meetings falls anywhere."""
    A,G,K,width,rho,naps,win,stray,seed,kw = job; X = world(seed,A,G,K,.6,'rule'); T = X['truth']; m = Local(A,G,width,seed,rho=rho,**kw); r = random.Random(seed*7+2); at = list(range(A)); r.shuffle(at); at = {str(a):i/A for i,a in enumerate(at)}
    todo = sorted((r.random() if win >= 1 or r.random() < stray else at[a]*(1-win)+win*r.random(),a,g) for (a,g),c in X['times'].items() for _ in range(c)); F = defaultdict(lambda:[(),(),[],[]]); t = 30; peak = []; marks = set(); n = len(todo)
    for i,(_,a,g) in enumerate(todo):
        d,b,y = T[a,g]; j = r.randint(-1,1); F[t][0],F[t][1] = a,g; F[t+d+j][2].append(b); F[t+d+j+9][3].append(y)
        if r.random() < .25: q = t+r.randint(1,30); F[q][2].append(str(r.randrange(16))); F[q+9][3].append(str(r.randrange(8)))
        t += r.randint(4,19)
        if i*naps//n != (i+1)*naps//n: marks.add(t)
    for i in range(t+90):
        x = F.pop(i,None); m.step(*x) if x else m.step()
        if i in marks:
            o,_ = m.look(); peak.append(int(np.unique(o[:,1]*2+o[:,2],return_counts=True)[1].max())); m.nap(1)
    m.nap(1); bad = audit(m); un = [x for x in T if x not in X['times']]; h = [m.read(*x) for x in un]; B = m.bundles()
    return dict(L=max(Counter((X['grp'][int(a)],g) for a,g in X['times']).values()),peak=max(peak),ok=100*sum(m.read(*x) == {T[x]} for x in X['times'])/len(X['times']),new=100*sum(a == {T[x]} for a,x in zip(h,un))/len(un),wrong=100*sum(bool(a) and a != {T[x]} for a,x in zip(h,un))/len(un),pure=100*sum(max(Counter(X['grp'][a] for a in v).values()) for v in B.values())/max(1,sum(map(len,B.values()))),bad=len(bad),beat=m.ev()['밤에 켜짐']/A,**weigh(m,len(X['times'])))
def go(ex, name, jobs, fn=life):
    R = list(ex.map(fn,jobs)); f = lambda k: st.mean(x[k] for x in R); print(f"{name} | 검수 {sum(x['bad'] for x in R)} L {f('L'):.0f} 실제 최대 {f('peak'):.0f} | 정답 {f('ok'):.1f} 새 조합 {f('new'):.1f}/{f('wrong'):.1f} 비트 {f('비트'):.1f} 묶음 {f('묶음'):.0f} 순도 {f('pure'):.1f} 단서마다 밤에 {f('beat'):.0f}번",flush=True); return R
OLD = dict(wake=0,shed=0,echo=0)
def grow(ex, S, A, win, stray, arms):
    width = {256:32,1024:64,4096:128,16384:256}[A]; print(f'\n== 단서 {A}, 창 {win:.4f}, 엉뚱한 만남 {100*stray:.0f}%, ρ 1/50',flush=True); B = None
    for name,kw in arms:
        R = go(ex,f'{name:10s}',[(A,8,4,width,.02,A//32,win,stray,s,kw) for s in S],flow); B = B or R; g = lambda k: (lambda d: f'{st.mean(d):+.1f} ± {st.stdev(d)/len(d)**.5:.1f}')([x[k]-y[k] for x,y in zip(R,B)]); print(f"      앞 회로와의 차이: 정답 {g('ok')} 새 조합 {g('new')} 비트 {g('비트')}",flush=True)
if __name__ == '__main__':
    what,lo,N = sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); S = range(lo,lo+N); ALL = [('앞 회로',OLD),('세 규칙',{}),('깨우기 뺌',dict(wake=0)),('놓기 뺌',dict(shed=0)),('군더더기 뺌',dict(echo=0))]
    with ProcessPoolExecutor(2) as ex:
        if what == 'limit':
            for G,A in ((8,256),(32,256),(128,64)):
                L0 = .65*A/4; Z = (1,1.5,2,3,4,5,6,8,11,15,20,28,40); Y = []
                for z in Z:
                    Y.append(st.mean(x['new'] for x in ex.map(life,[(A,G,4,64,z/L0,5,1,0,s,OLD) for s in S])))
                    if Y[-1] < 2: break
                k = next(i for i,y in enumerate(Y) if y < 50); at = Z[k-1]*(Z[k]/Z[k-1])**((Y[k-1]-50)/(Y[k-1]-Y[k])); print(f'맥락 {G} | 새 조합',' '.join(f'{z}:{y:.0f}' for z,y in zip(Z,Y)),f'| 절반이 되는 ρL {at:.1f} | 식 (겹치는 가지 {.36*G:.1f}개) {.36*G/1.5-1:.1f}',flush=True)
        if what == 'grow':
            for A in (256,1024,4096): grow(ex,S,A,64/A,0,ALL[:2] if A < 4096 else ALL)
            grow(ex,S,1024,1,0,ALL[:2]); grow(ex,S,4096,1/64,.1,ALL)
        if what == 'big': grow(ex,S,16384,1/256,0,ALL[1:2])
