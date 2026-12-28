"""The same drawn worlds for each circuit, differences world by world."""
from lot import *
OLDER = dict(ref=2,sheet=0,pure=0,alone=0)
def table(V, lo, N, ex):
    W = [draw(i) for i in range(lo,lo+N)]; R = {}; base_ = None
    for v,k in V:
        Z = go(lo,N,{v:k},ex)[v]; R[v] = Z; n = np.array([z['new'] for z in Z]); D = n-np.array([z['tnew'] for z in Z]); base_ = n if base_ is None else base_; d = n-base_; F = np.array([bool(w['faces']) for w in W]); ci = lambda x: f'{x.mean():+5.1f}±{1.96*x.std(ddof=1)/len(x)**.5:3.1f}'
        print(f"{v:16s} 표와의 차이 중앙 {np.median(D):+5.1f} 하위10% {np.quantile(D,.1):+6.1f} 최악 {D.min():+6.1f} 5안 {100*np.mean(D>-5):3.0f}% 두 얼굴 {np.median(D[F]):+5.1f} 하나 {np.median(D[~F]):+5.1f} | 첫째와 짝 차이 모두 {ci(d)} 두 얼굴 {ci(d[F])} 하나 {ci(d[~F])} | 겪은 {st.mean(z['seen'] for z in Z):5.1f} (표 {st.mean(z['tseen'] for z in Z):4.1f}) 비트 {st.median(z['bits'] for z in Z):4.1f} | 가장 나빠진 "+' / '.join(f"{d[i]:+.0f} {dict((k_,x) for k_,x in W[i].items() if x != DEF[k_])}" for i in np.argsort(d)[:3]),flush=True)
    return R
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex: table([('앞 회로',OLDER),('제 줄만',dict(OLDER,ref=3)),('고친 회로',{}),('외로운 줄 빼고',dict(alone=0)),('심판 빼고',dict(judge=0)),('거친 소자',FLAW)],int(sys.argv[1]),int(sys.argv[2]),ex)
