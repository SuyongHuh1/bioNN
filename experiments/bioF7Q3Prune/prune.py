"""Take one thing away at a time. What is lost, in the drawn worlds and in the ones that each rule was made for?"""
from drawn import *
from many import one_
import importlib.util
_h = importlib.util.spec_from_file_location('hush',str(HERE.parent/'bioF7Q3Hush'/'hush.py')); hush = importlib.util.module_from_spec(_h); sys.modules['hush'] = hush; _h.loader.exec_module(hush)      # the circuit before anything was taken away
KEY = {'기준':{},'우연30·밤20':dict(chance=.3,naps=20),'붐빔우연':dict(gap=0,chance=.2),'옮김':dict(move=.3),'무리12':dict(K=12),'얼굴K8':dict(faces=1,K=8),'얼굴K4':dict(faces=1)}
RULE = next(n for n in SIT if '규칙 넷에' in n)
def job(j):
    kind,x,k,s = j
    if k.get('hush'):
        if kind == 'lot': return hush.grow((draw(x),{},5000+x))
        if kind == 'key': return hush.grow((x,{},s))
        x = SIT[RULE](s); m = hush.Tissue(x['A'],x['G'],s,**{a:b for a,b in x['net'].items() if a in ('d1','d2','by')}); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); return score(m,x)
    return go_((x,k)) if kind == 'lot' else grow((x,k,s)) if kind == 'key' else dict(zip(('new','seen','t','굳음','켜짐'),one_((RULE,s,k))))
def prune(V, lo, N, S):
    base_ = kb = None; ci = lambda x: f'{x.mean():+5.2f}±{1.96*x.std(ddof=1)/len(x)**.5:.2f}'; W = [draw(i) for i in range(lo,lo+N)]
    print(f"{'':16s}{'뽑은 세계 짝 차이':>14s} 세포/참 켜진 닿는곳 평생 겪은 제접점 | "+' '.join(f'{n:>10s}' for n in list(KEY)+['규칙바뀜']),flush=True)
    with ProcessPoolExecutor(2) as ex:
        for v,k in V:
            J = [('lot',i,k,0) for i in range(lo,lo+N)]+[('key',w,k,s) for w in KEY.values() for s in S]+[('rule',0,k,s) for s in S]; R = list(ex.map(job,J,chunksize=2)); n = np.array([r['new'] for r in R[:N]]); base_ = n if base_ is None else base_; L_ = R[:N]
            q = [st.mean(r['new'] for r in R[N+i*len(S):N+(i+1)*len(S)]) for i in range(len(KEY)+1)]; kb = kb or q
            print(f"{v:16s}{ci(n-base_):>14s} {st.median(r['굳음']/(w['K']*(1+w['faces'])) for r,w in zip(L_,W)):6.2f} {st.median(r['켜짐'] for r in L_):5.0f} {st.median(r['닿는 곳'] for r in L_):5.0f} {st.median(r['평균 닿음'] for r in L_):5.0f} {st.mean(r['seen'] for r in L_):5.1f} {st.median(r['제접점'] for r in L_):6.0f} | "+' '.join(f'{a-b:+10.1f}' if v != V[0][0] else f'{a:10.1f}' for a,b in zip(q,kb))+f"  최악 {min(n-base_):+.0f}",flush=True)
VS = [('Q3-Hush',dict(hush=1)),('추린 것',{}),('거친 소자',ROUGH),('- 지침',dict(tire=0)),('- 이웃만 깸',dict(free=1)),('- 틀린 줄',dict(differ=0)),('- 빈 줄',dict(holes=0)),('- 두 줄',dict(pair=1,span=24)),('- 샘',dict(leak=0)),('- 답 없으면 뻗음',dict(calls=0)),('- 비기면 모두',dict(single=1)),('메아리: 자람',dict(echo=1)),('메아리: 뻗음',dict(echo=2)),('메아리: 지침',dict(echo=4)),('메아리: 셋 다',dict(echo=7))]
if __name__ == '__main__': prune(VS,int(sys.argv[1]),int(sys.argv[2]),range(int(sys.argv[3]),int(sys.argv[3])+int(sys.argv[4])))
