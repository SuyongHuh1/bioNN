"""Why more bundles are left with many cues: who stays in a small one, and what stops it from moving."""
import sys
from life import *
def look(job):
    arm,seed = job; W1 = world(seed,4096,8,4,.6,'rule'); m = make(arm)((7,21),(1,1),0,seed,512); live([m],W1,seed,lambda i: check(m)); m.rest(1)
    size = sorted(((len(v),len(m.lit(q)),q) for q,v in m.mem.items()),reverse=True); big = {}
    for n,l,q in size:
        g = W1['grp'][int(min(m.mem[q],key=int))]; big.setdefault(g,q)
    small = [q for q in m.mem if q not in big.values()]; why = Counter()
    for q in small:
        g = W1['grp'][int(min(m.mem[q],key=int))]; S,B = m.lit(q),m.lit(big[g]); same = S.keys()&B.keys(); foe = [pd for pd,c in B.items() if c in set(S.values()) and pd not in S]
        ghost = [pd for pd,c in S.items() if W1['truth'][str(int(min(m.mem[q],key=int))),c] != (pd[1],m.cells[pd[0]]['b'],m.cells[pd[0]]['y'])]
        true2 = [pd for pd in foe if W1['truth'][str(int(min(m.mem[big[g]],key=int))),B[pd]] == (pd[1],m.cells[pd[0]]['b'],m.cells[pd[0]]['y'])]
        why['겹침 2 미만' if len(same) < 2 else '눌림이 이김' if len(same)-1-2*len(foe) <= 0 else '크기가 비김' if len(S) >= len(B) else '갈 수 있음'] += 1; why['쌍'] += len(S); why['그중 틀린 답'] += len(ghost); why['같은 답인데 다른 세포'] += len(true2)
    return arm, len(m.mem), [x[:2] for x in size[:6]], '작은 묶음의 구성원 평균 %.1f'%(st.mean(len(m.mem[q]) for q in small) if small else 0), dict(why), dict(m.ev), 'Q 접점의 세기', dict(Counter(round(h[0]/h[1],2) for k,h in m.str.items() if k[2][0] == 'Q').most_common(5))
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex:
        for r in ex.map(look,[(a,0) for a in ('count','nine','five','rough9')]): print(*r, sep=' | ', flush=True)
