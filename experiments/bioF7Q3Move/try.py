import sys, json; from world import *
def one(j):
    n,k,s = j; W = world(s); m = live(W,**k); by = defaultdict(list); q = (C.c_int*64)(); f = (C.c_float*64)(); c = defaultdict(list); nt = []
    for a in range(W['A']):
        z = L5.ties(m.m.m,a,q,f); nt.append(z); t = [(f[i],q[i]) for i in range(z)]; [by[x].append(W['kind'][a]) for _,x in t]
        if t: c['top'].append((max(t)[1],W['kind'][a]))
    top = defaultdict(list); [top[x].append(z) for x,z in c['top']]; pu = lambda d: sum(Counter(v).most_common(1)[0][1] for v in d.values())/max(1,sum(map(len,d.values())))
    r = dict(세포=len(by),묶임=np.mean(nt),순도=100*pu(by),으뜸순도=100*pu(top),비트=m.bits()/len(W['e1']+W['e2']))
    for K in KIND: r[K] = 100*np.mean([m.ask(a,g)[0] == y for (a,g,x),y in zip(W['Q'],W['y']) if x == K])
    return n,r
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    S = json.loads(sys.argv[1]); N = int(sys.argv[2]); out = defaultdict(list)
    with ProcessPoolExecutor(__import__("os").cpu_count()) as ex: [out[n].append(r) for n,r in ex.map(one,[(n,k,s) for n,k in S.items() for s in range(N)])]
    for n,g in out.items(): print(f'{n:26s}',' '.join(f"{k} {np.mean([x[k] for x in g]):.1f}" for k in g[0]))
