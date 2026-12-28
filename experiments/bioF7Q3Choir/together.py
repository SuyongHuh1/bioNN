"""One at a time, or many at once. What is lost?"""
from drawn import *
from many import one_
KEY = {'기준':{},'우연30·밤20':dict(chance=.3,naps=20),'붐빔우연':dict(gap=0,chance=.2),'옮김':dict(move=.3),'무리12':dict(K=12),'얼굴K8':dict(faces=1,K=8),'얼굴K4':dict(faces=1)}
RULE = next(n for n in SIT if '규칙 넷에' in n)
def job(j):
    kind,x,k,s = j
    return go_((x,k)) if kind == 'lot' else grow((x,k,s)) if kind == 'key' else dict(zip(('new','seen','t','굳음','켜짐'),one_((RULE,s,k))))
def prune(V, lo, N, S):
    base_ = kb = None; ci = lambda x: f'{x.mean():+5.2f}±{1.96*x.std(ddof=1)/len(x)**.5:.2f}'; W = [draw(i) for i in range(lo,lo+N)]
    print(f"{'':16s}{'뽑은 세계 짝 차이':>14s} 세포/참 켜진 닿는곳 평생 겪은 제접점 | "+' '.join(f'{n:>10s}' for n in list(KEY)+['규칙바뀜']),flush=True)
    with ProcessPoolExecutor(2) as ex:
        for v,k in V:
            J = [('lot',i,k,0) for i in range(lo,lo+N)]+[('key',w,k,s) for w in KEY.values() for s in S]+[('rule',0,k,s) for s in S]; R = list(ex.map(job,J,chunksize=2)); n = np.array([r['new'] for r in R[:N]]); base_ = n if base_ is None else base_; L_ = R[:N]
            q = [st.mean(r['new'] for r in R[N+i*len(S):N+(i+1)*len(S)]) for i in range(len(KEY)+1)]; kb = kb or q
            print(f"{v:16s}{ci(n-base_):>14s} {st.median(r['굳음']/(w['K']*(1+w['faces'])) for r,w in zip(L_,W)):6.2f} {st.median(r['켜짐'] for r in L_):5.0f} {st.median(r['닿는 곳'] for r in L_):5.0f} {st.median(r['평균 닿음'] for r in L_):5.0f} {st.mean(r['seen'] for r in L_):5.1f} {st.median(r['제접점'] for r in L_):6.0f} | "+' '.join(f'{a-b:+10.1f}' if v != V[0][0] else f'{a:10.1f}' for a,b in zip(q,kb))+f"  최악 {min(n-base_):+.0f}",flush=True)
VS = [('차례대로',dict(crowd=0)),('더함 16',{}),('더함 64',dict(crowd=64)),('더함 256',dict(crowd=256)),('더함 256, 쉼 1',dict(crowd=256,busy=1.)),('가지 16',dict(sum=0)),('가지 256',dict(sum=0,crowd=256)),('가지, 동시 시작',dict(sum=0,crowd=4096,dice=0,burst=1)),('더함 16, 거친 소자',ROUGH)]
if __name__ == '__main__': prune(VS,int(sys.argv[1]),int(sys.argv[2]),range(int(sys.argv[3]),int(sys.argv[3])+int(sys.argv[4])))
