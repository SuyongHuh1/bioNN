"""All worlds of Q3-Weight, with and without the value."""
import sys, statistics as st
from pull import *
from concurrent.futures import ProcessPoolExecutor
from life import W, one, turn, lie, show
if __name__ == '__main__':
    lo,N = map(int,sys.argv[1:3]); pick = [list(W)[int(i)] for i in sys.argv[3].split(',')] if sys.argv[3] else []; arms = sys.argv[4].split(','); g = lambda d: f"{st.mean(d):+.2f} ± {st.stdev(d)/len(d)**.5:.2f}"
    with ProcessPoolExecutor(2) as ex:
        for w in pick:
            print('\n==', w); S = {a: show(ARMS[a], list(ex.map(one,[(a,s,*W[w]) for s in range(lo,lo+N)])), 4) for a in arms}
            for x,y in [(a,arms[0]) for a in arms[1:]]+([('heat','fixed')] if {'heat','fixed'} <= set(arms) else []):
                f = lambda k: g([k(i)-k(j) for i,j in zip(S[x],S[y])]); own = {'two':2,'fixed':6}.get(x,6)
                print(f"   {ARMS[x]} - {ARMS[y]}: 정답 {f(lambda r:r['ok']['회로'])} | 새 조합 맞음 {f(lambda r:r['new'][0])} 오답 {f(lambda r:r['new'][1])} | 묶음 {f(lambda r:r['q'])} | 값의 몫 {st.mean(own*r['q']/r['n'] for r in S[x]):.4f}비트", flush=True)
        for rule in ('rule','none'):
            print('\n== 30%는 다른 일이 따라옴, 단서 512', rule); B = None
            for a in arms: R = list(ex.map(lie,[(a,s,512,.3,rule) for s in range(lo,lo+N)])); B = B or R; print(f"{ARMS[a]:14s} 검수 {sum(x[3] for x in R)} | 바로 답함 {st.mean(x[0] for x in R):.1f} | 차이 {g([x[0]-y[0] for x,y in zip(R,B)])}", flush=True)
        print('\n== 규칙이 바뀜, 단서 1024. 새 답/옛 답, 그대로인 곳'); B = None
        for a in arms: R = list(ex.map(turn,[(a,s,1024) for s in range(lo,lo+N)])); B = B or R; print(f"{ARMS[a]:14s} 검수 {sum(b for _,b in R)} | "+' | '.join(f"{k}번 뒤 {st.mean(o[k][0] for o,_ in R):.1f}/{st.mean(o[k][1] for o,_ in R):.1f}, {st.mean(o[k][2] for o,_ in R):.1f}" for k in range(4))+f" | 한 번 뒤 차이 {g([x[0][1][0]-y[0][1][0] for x,y in zip(R,B)])}", flush=True)
