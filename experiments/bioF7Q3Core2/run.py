import random, sys, statistics as st
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from core2 import Core, Core2, Table2, calibrate
def data(seed):                                       # same task as Core1 bench.stress
    r = random.Random(seed); D = []
    for half in range(2):
        kinds = ['single']*21+['diff']*(10+half)+['same']*(11-half); r.shuffle(kinds)
        for k in kinds:
            a,g = str(len(D)), r.randrange(2); b,c = r.sample(range(16),2); y,z = r.sample(range(16),2)
            P = [(7,b,y),(21,b if k=='same' else c,z)]
            D.append((a,g,P if k!='single' else [r.choice(P)]))
    return D
def calib(seed, n):
    r = random.Random(seed+10000); ev = defaultdict(lambda:[False,[]]); t = 30
    for _ in range(4096):
        ev[t][0] = True; ev[t+r.choice((7,21))+r.randint(-n,n)][1].append(r.randrange(16)); t += r.randint(4,19)
    return calibrate([ev[i] if i in ev else (False,[]) for i in range(t+40)])
def play(net, rows, r, n, m, noise=0, drop=0):
    F = defaultdict(lambda:[(),(),[],[]]); t = net.t+30
    for a,g,P in rows:
        F[t][0], F[t][1] = a, g
        for d,b,y in P:
            j = r.randint(-n,n); tb = t+d+j; ty = tb+9+r.randint(-m,m); lb,ly = r.random()<drop, r.random()<drop
            if not lb: F[tb][2].append(b)
            if not ly: F[ty][3].append(y)
        if r.random() < noise:                         # unrelated B,Y pair at a random moment
            q = t+r.randint(1,30); F[q][2].append(r.randrange(16)); F[q+9][3].append(r.randrange(16))
        t += r.randint(4,19)
    for i in range(net.t, t+60): net.step(*F[i]) if i in F else net.step()
def score(net, D):
    ok = miss = extra = 0
    for a,g,P in D:
        T = Counter((d,str(b),str(y)) for d,b,y in P); O = Counter((d,b,y) for d,_,b,y in net.spikes(a,g))
        ok += T == O; miss += bool(T-O); extra += bool(O-T)
    return [100*x/len(D) for x in (ok,miss,extra)]
def one(job):
    seed,n,m,noise,drop = job; D = data(seed);
    try: cal = calib(seed,n)
    except ValueError: return None
    (c1,w1),(c2,w2) = cal; out = {'cal':[c1,w1,c2,w2]}
    arms = dict(Core1=lambda: Core([7,21],'raw',seed), window=lambda: Core2((c1,c2),(w1,w2),m,seed,reliab=False),
                count=lambda: Core2((c1,c2),(0,0),0,seed), Core2=lambda: Core2((c1,c2),(w1,w2),m,seed), Core2x4=lambda: Core2((c1,c2),(w1,w2),m,seed,32),
                table=lambda: Table2((c1,c2),(w1,w2),m,seed))
    for k,f in arms.items():
        net = f(); r = random.Random(seed+5000)
        for rep in range(1,9):
            rows = D[:]; r.shuffle(rows); play(net, rows, r, n, m, noise, drop)
            if rep in (1,2,4,8): out[k,rep] = score(net, D)
    return out
if __name__ == '__main__':
    lo,N = int(sys.argv[1]), int(sys.argv[2])
    with ProcessPoolExecutor(2) as ex:
        for n,m,z,q in [(0,0,0,0),(1,0,0,0),(2,0,0,0),(3,0,0,0),(4,0,0,0),(1,1,0,0),(2,2,0,0),(2,0,.5,.1)]:
            R0 = list(ex.map(one, [(s,n,m,z,q) for s in range(lo,lo+N)])); R = [x for x in R0 if x]
            if len(R) < 2: print(f'== ±{n} calibration failed', N-len(R), 'of', N); continue
            print(f'== A→B ±{n}, B→Y ±{m}, 잡음 {z}, 누락 {q} | 교정 실패 {N-len(R)}/{N} | calibrated', Counter(tuple(x['cal']) for x in R).most_common(2))
            for k in ['Core1','window','count','Core2','Core2x4','table']:
                print(f'{k:8s}', ' | '.join(f'x{q} '+'/'.join(f'{st.mean(x[k,q][i] for x in R):.1f}' for i in range(3)) for q in (1,2,4,8)),
                      f'  se8={st.stdev(x[k,8][0] for x in R)/len(R)**.5:.1f}', flush=True)
