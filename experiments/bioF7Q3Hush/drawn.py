"""Worlds drawn by lot, with all their timing noise, lived pulse for pulse by the sheet and by the circuits before it."""
from hush import *
from lot import draw
ROUGH = dict(spread=.3,shake=.3,fail=.1)
def go_(j): i,k = j; w = draw(i); k = dict(k); return (old if k.pop('old',0) else grow)((w,k,5000+i))
def drawn(V, lo, N):
    W = [draw(i) for i in range(lo,lo+N)]; F = np.array([bool(w['faces']) for w in W]); base_ = T = None; ci = lambda x: f'{x.mean():+5.1f}±{1.96*x.std(ddof=1)/len(x)**.5:3.1f}'
    with ProcessPoolExecutor(2) as ex:
        for v,k in V:
            R = list(ex.map(go_,[(i,k) for i in range(lo,lo+N)],chunksize=2)); n = np.array([r['new'] for r in R]); T = np.array([r['tnew'] for r in R]) if 'tnew' in R[0] else T if T is not None else n*np.nan; base_ = n if base_ is None else base_; d = n-base_; D = n-T
            print(f"{v:12s} 새 {n.mean():5.1f} 겪은 {st.mean(r['seen'] for r in R):5.1f} | 표와 중앙 {np.median(D):+5.1f} 하위10% {np.quantile(D,.1):+6.1f} 최악 {D.min():+6.1f} | 짝 {ci(d)} 두 얼굴 {ci(d[F])} 하나 {ci(d[~F])}"+(f" | 굳은 세포/참 {st.median(r['굳음']/(w['K']*(1+w['faces'])) for r,w in zip(R,W)):.2f} 가지길이 {st.median(r['가지'] for r in R):.1f} 닿는 곳 {st.median(r['닿는 곳'] for r in R):.0f} 평생 {st.median(r['평균 닿음'] for r in R):.0f}" if '굳음' in R[0] else '')+' | 나빠진 '+' / '.join(f"{d[i]:+.0f} { {a:b for a,b in W[i].items() if b != DEF[a]} }" for i in np.argsort(d)[:3]),flush=True)
if __name__ == '__main__': drawn([('Q3-Ties',dict(old=1)),VS[0],('어디나 닿음',dict(wires=0,**WIRE))]+VS[1:]+[('거친 소자',ROUGH)],int(sys.argv[1]),int(sys.argv[2]))
