"""After everything: why does a bundle still stand apart from the largest one of its group?"""
from watch import *
def rest_of(job):
    arm,seed,A,kw = job; W = world(seed,A,8,4,.6,'rule'); m = make(arm,**kw)((7,21),(1,1),0,seed,A//8); T = W['truth']; live([m],W,seed,lambda i: base.check(m)); m.rest(1)
    grp = {q: W['grp'][int(min(v,key=int))] for q,v in m.mem.items()}; big = {}; why = Counter(); who = Counter(); right = lambda q,pd,g: T[min(m.mem[q],key=int),g] == (pd[1],m.cells[pd[0]]['b'],m.cells[pd[0]]['y'])
    for q in sorted(m.mem, key=lambda q: -len(m.mem[q])): big.setdefault(grp[q],q)
    for q in m.mem:
        B = big[grp[q]]
        if q == B: continue
        S,X = m.lit(q),m.lit(B); same = S.keys()&X.keys(); foe = [pd for pd,g in X.items() if g in set(S.values()) and pd not in S]; net = len(same)-1-HUSH*len(foe)
        if net > 0: k = '길은 열림'
        elif any(not right(q,pd,S[pd]) for pd in S if S[pd] in {X[f] for f in foe}): k = '제 접점이 틀림'
        elif any(not right(B,pd,X[pd]) for pd in foe): k = '큰 쪽 접점이 틀림'
        elif foe: k = '같은 답, 다른 세포'
        else: k = '겹침이 모자람'
        why[k] += 1; who[k] += len(m.mem[q])
    return arm, kw, len(m.mem), dict(why), '구성원', dict(who), '세포 하나에 같은 맥락·지연·답이 둘 이상', sum(v-1 for v in Counter((c['g'][d],d,c['b'],c['y']) for c in m.cells.values() for d in (7,21) if c['g'].get(d) is not None).values())
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(rest_of,[(a,s,4096,{}) for a in ('none','heat') for s in (0,1)]): print(*r, flush=True)
