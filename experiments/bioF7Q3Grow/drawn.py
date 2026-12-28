"""Worlds drawn by lot, lived by the growing memory and by the two circuits before it. No timing noise for anyone."""
from grow import *
from lot import draw
def go_(j): i,k = j; w = draw(i); k = dict(k); return (old if k.pop('old',0) else grow)((w,k,5000+i))
def drawn(V, lo, N):
    W = [draw(i) for i in range(lo,lo+N)]; F = np.array([bool(w['faces']) for w in W]); base_ = None; ci = lambda x: f'{x.mean():+5.1f}±{1.96*x.std(ddof=1)/len(x)**.5:3.1f}'; T = None
    with ProcessPoolExecutor(2) as ex:
        for v,k in V:
            R = list(ex.map(go_,[(i,k) for i in range(lo,lo+N)],chunksize=2)); n = np.array([r['new'] for r in R]); T = np.array([r.get('tnew',np.nan) for r in R]) if T is None else T; base_ = n if base_ is None else base_; d = n-base_; D = n-T
            print(f"{v:14s} 새 {n.mean():5.1f} 겪은 {st.mean(r['seen'] for r in R):5.1f} | 표와 중앙 {np.median(D):+5.1f} 하위10% {np.quantile(D,.1):+6.1f} 최악 {D.min():+6.1f} | 짝 {ci(d)} 두 얼굴 {ci(d[F])} 하나 {ci(d[~F])}"+(f" | 굳은 세포/참 무리 중앙 {st.median(r['굳은 세포']/(w['K']*(1+w['faces'])) for r,w in zip(R,W)):.2f}, 맡긴 뒤 겪은 {st.mean(r['seen2'] for r in R):.1f}" if 'seen2' in R[0] else '')+' | 나빠진 '+' / '.join(f"{d[i]:+.0f} { {a:b for a,b in W[i].items() if b != DEF[a]} }" for i in np.argsort(d)[:3]),flush=True)
if __name__ == '__main__': drawn([('Q3-Ties',dict(old=1)),('Q3-Large+국소',OLD_),('자람',{}),('막지 않음',dict(both=1,wakes=1,echo=1)),('메아리 셈',dict(echo=1)),('크기 두 배',dict(up=.2,dn=.2)),('크기 절반',dict(up=.05,dn=.05)),('밤 세 배',dict(nights=30))],int(sys.argv[1]),int(sys.argv[2]))
