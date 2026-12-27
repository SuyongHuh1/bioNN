"""Values along the way. At each of the five rests: bundles, how much of a group sits in its largest bundle, activity, direction of moves."""
from pull import *
import statistics as st
from concurrent.futures import ProcessPoolExecutor
from world import world, live
def look(job):
    arm,seed,A,G,K,kw = job; W = world(seed,A,G,K,.6,'rule'); m = make(arm,**kw)((7,21),(1,1),0,seed,max(32,A//8)); rows = []; bad = []; old = Counter()
    def snap(i=None):
        nonlocal old
        size = {q: Counter(W['grp'][int(a)] for a in v) for q,v in m.mem.items()}; top = Counter(); tot = Counter(W['grp'])
        for c in size.values():
            for g,n in c.items(): top[g] = max(top[g],n)
        T = [(k,v-old[k]) for k,v in m.way.items()]; old = Counter(m.way); go = {w: sum(v for k,v in T if k[1] == w and k[2] == '감') for w in ('큰 쪽','작은 쪽')}
        H = sorted((len(v),round(m.warm(q),2)) for q,v in m.mem.items()); x = [a for a,_ in H]; y = [b for _,b in H]
        rows.append((len(m.mem), 100*sum(top.values())/sum(tot.values()), go['큰 쪽'], go['작은 쪽'], st.correlation(x,y) if len(set(x)) > 1 and len(set(y)) > 1 else float('nan'), y[0] if y else 0, st.median(y) if y else 0, y[-1] if y else 0))
        return bad
    def chk(i): bad.extend(base.check(m)); snap()
    live([m],W,seed,chk); m.rest(1); bad += audit_pull(m); snap()
    new = [p for p in W['truth'] if p not in W['times']]; n = len(W['times']); rd = lambda P: 100*sum(m.read(*p) == {W['truth'][p]} for p in P)/len(P)
    wrong = 100*sum(bool(m.read(*p)) and m.read(*p) != {W['truth'][p]} for p in new)/len(new); pure = 100*sum(max(Counter(W['grp'][int(a)] for a in v).values()) for v in m.mem.values())/max(1,len(m.bun))
    return dict(rows=rows,bad=len(bad),ok=rd(W['times']),new=rd(new),wrong=wrong,pure=pure,con=len(m.str),q=len(m.mem))
def table(tag, R, full=True):
    M = lambda k: st.mean(r[k] for r in R); print(f"{tag:26s} 검수 {sum(r['bad'] for r in R)} | 정답 {M('ok'):.1f} 새 조합 {M('new'):.1f}/{M('wrong'):.1f} 순도 {M('pure'):.1f} 접점 {M('con'):.0f} 묶음 {M('q'):.1f}", flush=True)
    if full:
        for i in range(len(R[0]['rows'])): x = [st.mean(r['rows'][i][j] for r in R) for j in range(8)]; print(f"     때 {i+1}: 묶음 {x[0]:.0f} | 큰 묶음에 모임 {x[1]:.0f}% | 큰 쪽으로 {x[2]:.0f} 작은 쪽으로 {x[3]:.0f} | 구성원과 값의 상관 {x[4]:.2f} | 값 작은 묶음 {x[5]:.2f} 가운데 {x[6]:.2f} 큰 묶음 {x[7]:.2f}", flush=True)
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex:
        A,seeds = int(sys.argv[1]),range(*map(int,sys.argv[2].split(':'))); full = len(sys.argv) > 4
        for a,kw in eval(sys.argv[3]): table(ARMS[a]+' '+str(kw), list(ex.map(look,[(a,s,A,8,4,kw) for s in seeds])), full)
