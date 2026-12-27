"""30% of outcomes are something else. For every known pair that does not answer right: which contact let go?"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'bioF7Q3Pull'))
from pull import *
import statistics as st
from concurrent.futures import ProcessPoolExecutor
from world import world, live
def sort(m, W, P):
    c = Counter(); T = W['truth']; ans = lambda k: (k[1],m.cells[k[0]]['b'],m.cells[k[0]]['y'])
    for a,g in P:
        r = m.read(a,g); t = T[a,g]; own = m._of(a,g); b = m.bun.get(a); Q = m._of(b[0],g) if b else []
        if r == {t}: c['맞음'] += 1; continue
        kind = '틀린 답' if r and t not in r else '맞는 답에 다른 것도' if r else '침묵'
        if b: why = '묶음의 맞는 접점이 약해짐' if any(ans(k) == t and not m.sure(k) for k in Q) else '묶음에 맞는 접점 없음' if not any(ans(k) == t for k in Q) else '묶음은 맞음, 제 접점이 가림'
        else: why = '묶음 없음, 제 접점 약함' if any(ans(k) == t for k in own) else '묶음 없음, 제 접점 없음'
        c[f'{kind}: {why}'] += 1
    return c
def look(job):
    arm,seed,rule,p,kw = job; W = world(seed,512,8,4,.6,rule); L = dict(W,truth=base.Liar(W['truth'],p,seed),times={k:8 for k in W['times']}); m = make(arm,**kw)((7,21),(1,1),0,seed,64); live([m],L,seed,lambda i: base.check(m)); e = Counter(m.ev); m.rest(1); c = sort(m,W,W['times']); n = len(W['times'])
    q = [m.str[k][0] for k in m.str if k[2][0] == 'Q' and W['truth'].get((min(m.mem[k[2]],key=int),m.cells[k[0]]['g'][k[1]])) == (k[1],m.cells[k[0]]['b'],m.cells[k[0]]['y'])]
    return {k:100*v/n for k,v in c.items()}, dict(e), len(m.mem), 100*sum(x <= .5 for x in q)/max(1,len(q)), 100*len(m.bun)/len(m.met)
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex:
        for rule in ('rule','none'):
            for a in ('none','heat','fixed'):
                R = list(ex.map(look,[(a,s,rule,.3,{}) for s in range(4)])); K = Counter()
                for c,*_ in R:
                    for k,v in c.items(): K[k] += v/len(R)
                print(rule, ARMS[a], '|', ' | '.join(f'{k} {v:.1f}' for k,v in K.most_common(6)), '|| 떠남 %.0f 옮김 %.0f 놓음 %.0f | 묶음 %.0f | 묶음의 맞는 접점 중 절반 이하 %.1f%% | 묶인 단서 %.0f%%'%(*[st.mean(r[1].get(k,0) for r in R) for k in ('left','moved','let go')],*[st.mean(r[i] for r in R) for i in (2,3,4)]), flush=True)
