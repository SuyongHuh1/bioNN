"""The same two-faced worlds lived by each circuit; differences are taken world by world."""
from shape import *
WS = {'K4':dict(faces=1),'K8':dict(faces=1,K=8),'K8x3':dict(faces=1,K=8,often=3),'K4붐빔':dict(faces=1,gap=0),'하나':dict(),'우연30':dict(chance=.3),'K4x4':dict(faces=1,often=4)}
def one(j):
    w,kn,s = j; x = make(s,w); m = Local(x['A'],x['G'],x['width'],s,**{**NEW,**kn}); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); ok = lambda L_: 100*st.mean(m.read(a,g_) == {(e[0],str(e[1]),str(e[2]))} for (a,g_),e in L_); return ok(x['new']),ok(x['seen'])
def compare(V, S, W=('K4','K8','K8x3')):
    J = [(WS[w],k,s) for w in W for _,k in V for s in S]
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(one,J,chunksize=2))
    n = len(S); i_ = 0; D = defaultdict(list); print(' '*20+''.join(f'{w:>26s}' for w in W)+'   새 조합 | 첫째와의 차이 ± 95%'); rows = defaultdict(str)
    for w in W:
        base_ = None
        for v,_ in V:
            z = R[i_:i_+n]; i_ += n; a_ = [q[0] for q in z]; base_ = base_ or a_; d = [p-q for p,q in zip(a_,base_)]; D[v] += d; rows[v] += f'{st.mean(a_):12.1f} {st.mean(q[1] for q in z):4.0f} {st.mean(d):+5.1f}±{1.96*st.stdev(d)/n**.5:3.1f}'
    for v,_ in V: d = D[v]; print(f'{v:20s}'+rows[v]+f'   모두 {st.mean(d):+.1f}±{1.96*st.stdev(d)/len(d)**.5:.1f}',flush=True)
OLDER = dict(ref=2,sheet=0,pure=0,alone=0)
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2])
    compare([('앞 회로 (전역 최저)',OLDER),('제 줄만',dict(OLDER,ref=3)),('고친 회로',{}),('외로운 줄 빼고',dict(alone=0)),('한 얼굴 물기 빼고',dict(pure=0)),('이어진 채 시작',dict(dawn=1)),('제 접점만 견줌',dict(teach=0))],range(lo,lo+N),list(WS))
