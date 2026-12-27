"""Worlds drawn by lot, not chosen: every knob at once. Where does it fall furthest behind the free table, and what do those worlds share?"""
from worlds import *
def draw(i):
    r = random.Random(77000+i); c = r.choice
    w = dict(A=c((256,512,1024)),G=c((6,8,12,16,24)),K=c((2,3,4,6,8,12)),frac=c((.4,.5,.6,.75)),often=c((1,2,4)),noise=c((0,.25,.5,1,2)),gap=c((0,1,2,2,3)),jitter=c((0,1,1,2)),naps=c((3,5,10,20)),pair=c((0,0,0,.2)),move=c((0,0,.2,.4)),faces=c((0,0,1)),exc=c((0,0,.05,.1)),chance=c((0,0,.1,.2)),late=c((2,3)))
    while w['A']*w['G']*w['frac']*w['often'] > 8000: w['often'] = max(1,w['often']//2) if w['often'] > 1 else 1; w['A'] = w['A']//2 if w['often'] == 1 and w['A']*w['G']*w['frac'] > 8000 else w['A']      # no life longer than about 20000 meetings
    return w
FLAW = dict(shake=.3,fail=.05,spread=.2,lose=.02)
def go(lo, N, arms, ex): return {a:list(ex.map(run,[(draw(i),kn,5000+i) for i in range(lo,lo+N)],chunksize=2)) for a,kn in arms.items()}
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2]); OFF = dict(claim=0,mineok=0,path=0,most=0); arms = {'앞 회로':dict(OFF,n=1),'앞 회로, 창 2':OFF,'고친 회로':{},'  돌아가는 길 뺌':dict(path=0),'  남의 것 거르기 뺌':dict(claim=0),'  내 것 왔음 뺌':dict(mineok=0),'  가장 찬 가지 뺌':dict(most=0),'고친 회로, 거친 소자':FLAW}
    if len(sys.argv) > 3: arms = {k:arms[k] for k in sys.argv[3].split('/')}; 
    with ProcessPoolExecutor(2) as ex: R = go(lo,N,arms,ex)
    for a,Z in R.items():
        d = sorted(z['new']-z['tnew'] for z in Z); print(f"{a:16s} 표와의 차이: 중앙 {st.median(d):+5.1f} | 하위 10% {d[N//10]:+6.1f} | 최악 {d[0]:+6.1f} | 5 안 {100*sum(x > -5 for x in d)/N:3.0f}% 20 넘게 {100*sum(x < -20 for x in d)/N:3.0f}% | 겪은 것 차이 중앙 {st.median(z['seen']-z['tseen'] for z in Z):+5.1f} 최악 {min(z['seen']-z['tseen'] for z in Z):+6.1f} | 틀린 답 {st.mean(z['wrong'] for z in Z):4.1f} (표 100-맞음 가운데) 비트 {st.median(z['bits'] for z in Z):4.1f}",flush=True)
    W = [draw(i) for i in range(lo,lo+N)]
    for a in R:
        D = np.array([z['new']-z['tnew'] for z in R[a]]); q = lambda f: (lambda v: f"{np.median(v):+6.1f} ({len(v)}개)" if len(v) else '-')(np.array([d for d,w in zip(D,W) if f(w)]))
        print(f"{a:16s} 흔들림 0~1: {q(lambda w:w['jitter']<2)} | 흔들림 2: {q(lambda w:w['jitter']==2)} | 흔들림 0~1이고 두 얼굴 아님: {q(lambda w:w['jitter']<2 and not w['faces'])}, 두 얼굴: {q(lambda w:w['jitter']<2 and w['faces'])} | 붐빔(0,1): {q(lambda w:w['jitter']<2 and w['gap']<2)}, 보통: {q(lambda w:w['jitter']<2 and w['gap']>=2)}")
        keys = list(W[0]); X = np.array([[float(w[k]) for k in keys] for w in W]); X = (X-X.mean(0))/(X.std(0)+1e-9); c = np.linalg.solve(X.T@X+3*np.eye(len(keys)),X.T@(D-D.mean())); print('    차이를 만드는 축 (한 표준편차마다 %p):',' '.join(f'{k} {v:+.1f}' for v,k in sorted(zip(c,keys),key=lambda z:-abs(z[0]))[:7]))
        print('    가장 나쁜 넷:',' / '.join(f"{D[i_]:+.0f} "+str({k:v for k,v in W[i_].items() if v != DEF[k]}) for i_ in np.argsort(D)[:4]))
