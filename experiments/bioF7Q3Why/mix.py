"""Why do kinds get mixed? (1) could anybody sort this life? (2) when does the mixing happen? (3) is a better cell there and not found, or is there none?
python3 mix.py knobs-json first worlds world-json [crp]"""
from why import *
L5.says.argtypes = [C.c_void_p,C.c_int,C.c_void_p]
def rules(W):
    A,G,K = W['A'],W['G'],W['K']; X = np.full((K,G),-1)
    for k in range(K):
        z = W['Z'][W['kind'] == k]
        for g in range(G):
            if len(z): X[k,g] = np.bincount(z[:,g],minlength=V).argmax()
    return X
def cells(W, m):      # what each lit cell says on each context
    G = W['G']; n = 1600 if 'side' not in W else W['side']**2; o = (C.c_int*(6*G))(); D_ = {}
    for c in range(n):
        L5.says(m.m.m,c,o); v = np.full(G,-1)
        for s in range(2*G):
            if o[3*s] == 7: x = m.back.get((s//2,(o[3*s+1],o[3*s+2]))); v[s//2] = -1 if x is None else x
        if (v >= 0).any(): D_[c] = v
    return D_
def look(W, m, seen):
    """seen: the table of last experiences so far"""
    A,G = W['A'],W['G']; kind = W['kind']; R_ = rules(W); D_ = cells(W,m); q = (C.c_int*64)(); f = (C.c_float*64)(); T = []
    for a in range(A): n = L5.ties(m.m.m,a,q,f); T.append({q[i]:f[i] for i in range(n)})
    mem_ = defaultdict(list); [mem_[c].append(a) for a,t in enumerate(T) for c in t]; ids = list(D_); X = np.array([D_[c] for c in ids]); at = {c:i for i,c in enumerate(ids)}
    fit = np.array([[(x[x >= 0] == R_[k][x >= 0]).mean() for k in range(W['K'])] for x in X]); led = fit.argmax(1); pure = fit.max(1); size = np.array([len(mem_[c]) for c in ids]); words = (X >= 0).sum(1)
    big = size >= 2; good = {}; [good.__setitem__(int(k),max(good.get(int(k),0),p*w/G)) for k,p,w in zip(led[big],pure[big],words[big])]
    o = Counter(); N = 0
    for a in range(A):
        k = seen[a] >= 0
        if k.sum() < 3 or not T[a]: continue
        N += 1; h = ((X == seen[a])&k&(X >= 0)).sum(1); mi = ((X != seen[a])&k&(X >= 0)).sum(1); mine = at.get(max(T[a],key=T[a].get)); sc = h-mi-(h+mi)/V+0.; own_ = fit[:,kind[a]]
        if mine is None: N -= 1; continue
        b = sc.argmax(); o['맞는 줄'] += h[mine]; o['어긋난 줄'] += mi[mine]; o['내 종류의 묶음에 있음'] += led[mine] == kind[a]; o['딴 종류 묶음에 있는데 그보다 잘 맞는 묶음이 따로 있음'] += led[mine] != kind[a] and sc[b] > sc[mine]; o['가장 잘 맞는 묶음으로 갔다면 내 종류'] += led[b] == kind[a]
    ps = np.array([[np.mean([kind[y] == kind[a] for y in mem_[c] if y != a]) for c in T[a] if len(mem_[c]) > 1] and np.mean([np.mean([kind[y] == kind[a] for y in mem_[c] if y != a]) for c in T[a] if len(mem_[c]) > 1]) or 0. for a in range(A) if T[a]])
    return {'같이 묶인 것 가운데 같은 종류':ps.mean(),'묶음이 하는 말이 한 종류와 맞는 비율':np.average(pure[big],weights=size[big]),'그런 묶음을 가진 종류(90% 넘게 맞고 맥락 3/4 넘게 앎)':np.mean([good.get(k,0) > .675 for k in range(W['K'])]),'둘 이상 든 묶음':big.sum(),**{k:x/max(N,1) for k,x in o.items()}}
def stages(j):
    s,wk,k,crp = j; W = world(s,**wk); k = dict(k); rest = k.pop('rest',2); 
    if 'side' in k: W['side'] = k['side']
    put5(k.pop('odds',.02),3,k.pop('fair',0),k.pop('aim',0)); m = Mem(W['A'],W['G'],s,**k); n = len(W['e1']); S = np.full((W['A'],W['G']),-1); out = {}
    for i in range(4):
        e = W['e1'][i*n//4:(i+1)*n//4]; m.live(e,2); [S.__setitem__((a,g),v) for a,g,v in e]; out[f'삶 {i+1}/4'] = look(W,m,S)
    m.live([],rest); out['쉬고 나서'] = look(W,m,S); m.live(W['e2'],2); m.live([],4); [S.__setitem__((a,g),v) for a,g,v in W['e2']]; out['끝'] = look(W,m,S)
    if crp:
        P = together(S,s); np.fill_diagonal(P,0); kind = W['kind']; same = kind[:,None] == kind; out['끝까지 고쳐 가며 가른 것(CRP)'] = {'같이 묶인 것 가운데 같은 종류':np.nanmean((P*same).sum(1)/np.maximum(P.sum(1),1e-9)),'같은 종류 가운데 같이 묶인 비율':((P*same).sum(1)/np.maximum(same.sum(1)-1,1)).mean()}
        R_ = rules(W); k_ = S >= 0; h = np.array([((S == r)&k_).sum(1) for r in R_]).T; out['종류의 규칙을 다 아는 사람'] = {'제 종류를 맞힘':(h.argmax(1) == kind).mean()}
    return out
if __name__ == '__main__':
    k = json.loads(sys.argv[1]); lo,a = map(int,sys.argv[2:4]); wk = json.loads(sys.argv[4]); crp = len(sys.argv) > 5
    with ProcessPoolExecutor(os.cpu_count()) as ex: R = list(ex.map(stages,[(lo+i,wk,k,crp) for i in range(a)]))
    st_ = list(R[0]); keys = list(R[0]['끝'])
    for q in keys: print(f"{q:36s} "+' '.join(f"{np.mean([r[s][q] for r in R]):6.2f}" for s in st_ if q in R[0][s]))
    print('열:',' | '.join(st_[:6]))
    for s in st_[6:]: print(s,{q:round(float(np.mean([r[s][q] for r in R])),3) for q in R[0][s]})
