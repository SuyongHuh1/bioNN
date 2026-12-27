"""Q3-Bundle's tests, unchanged, with the picking code replaced by races."""
import sys, statistics as st
from concurrent.futures import ProcessPoolExecutor
from spike import *
import measure
LOG = []; AUDIT = measure.audit_bundle
def nap_then_audit(m, *k):                                       # called at five moments of life
    if getattr(m,'naps',0) and not m.done: m.day += 1; m.nap(m.naps, m.day)
    return AUDIT(m, *k)
measure.audit_bundle = nap_then_audit
def one(job):
    arm,rest,*c = job
    class M(Bundle if arm == 'code' else Spike):
        naps, day, done = (1 if arm not in ('code','race') else 0), 0, False
        def __init__(s, *k, **q):
            super().__init__(*k, **q)
            if arm == 'rough': s.spread, s.lose = .3, .05
            if arm == 'rougher': s.spread, s.lose = .5, .15
            if arm == 'low': s.full = 32
            if arm == 'high': s.full = 128
        def nap(s, r, seed): super().rest(r, 1000+seed)
        def rest(s, rounds, seed=0): before = dict(s.ev); n = len(s.bun); s.done = True; super().rest(rest,seed); LOG.append((n,len(s.bun),getattr(s,'busy',0),s.t,before.get('cut off',0)))
    measure.Bundle = M; r = measure.one(tuple(c)); r['log'] = LOG[-1]; return r
def show(tag, R):
    M = lambda f: st.mean(f(x) for x in R)
    print(f"{tag:22s} 검수 {sum(x['bad'] for x in R)} | 정답 쉬기전 {M(lambda x:x['ok']['쉬기전']):.1f} 뒤 {M(lambda x:x['ok']['회로']):.1f} | 지킴 {M(lambda x:x['keep']):.1f} | 새 조합 {M(lambda x:x['new'][0]):.1f}/{M(lambda x:x['new'][1]):.1f} | 비트 {M(lambda x:x['bits']['bundle']/x['n']):.1f} (색인 {M(lambda x:x['bits']['csr']/x['n']):.1f}) | 접점 쉬기전 {M(lambda x:x['con']['쉬기전']):.0f} 뒤 {M(lambda x:x['con']['직접']+x['con']['묶음']):.0f} | 구성원 {M(lambda x:x['log'][0]):.0f}→{M(lambda x:x['log'][1]):.0f} 묶음 {M(lambda x:x['q']):.1f} 순도 {M(lambda x:x['pure']):.1f} | 산 틱 {M(lambda x:x['log'][3]):.0f} 쉰 틱 {M(lambda x:x['log'][2]):.0f} | 남은 구조 {M(lambda x:x['alg']['나머지위쪽K']):.1f} 섞으면 {M(lambda x:x['alg']['섞은나머지']):.1f} | {M(lambda x:x['sec']):.0f}s", flush=True)
    return R
W = {'무리 4, 단서 256':(256,8,4,.6,'rule',32,0), '무리 4, 단서 1024':(1024,8,4,.6,'rule',32,0), '무리 64, 단서 1024':(1024,8,64,.6,'rule',32,0), '규칙 없음, 단서 1024':(1024,8,4,.6,'none',32,0), '맥락 32':(64,32,4,.6,'rule',32,0), '맥락 128':(64,128,4,.6,'rule',32,0), '예외 10%':(1024,8,4,.6,'rule',32,.1), '겪은 비율 30%':(1024,8,4,.3,'rule',32,0), '무리 4, 단서 4096':(4096,8,4,.6,'rule',32,0), '맥락 512':(64,512,4,.6,'rule',32,0)}
if __name__ == '__main__':
    lo,N = map(int,sys.argv[1:3]); names = list(W); pick = [names[int(i)] for i in sys.argv[3].split(',')] if len(sys.argv) > 3 else names; arms = [(a.split(':')[0],int(a.split(':')[1])) for a in (sys.argv[4] if len(sys.argv) > 4 else 'code:3,race:3').split(',')]
    with ProcessPoolExecutor(2) as ex:
        for w in pick:
            print('\n==', w)
            S = {}
            for a,r in arms: S[a] = show(f"{dict(code='코드가 고름',race='경주, 끝에',days='경주, 사이사이',rough='문턱±30% 펄스-5%',rougher='문턱±50% 펄스-15%',low='문턱 절반',high='문턱 두 배')[a]} 쉬기 {r}번", list(ex.map(one, [(a,r,s,*W[w]) for s in range(lo,lo+N)])))
            for x,y in (('days','race'),('days','code'),('rougher','days')):
                if x in S and y in S:
                    f = lambda k: [k(i)-k(j) for i,j in zip(S[x],S[y])]; g = lambda d: f"{st.mean(d):+.2f} ± {st.stdev(d)/len(d)**.5:.2f}"
                    print(f"   {x} - {y}: 정답 {g(f(lambda r:r['ok']['회로']))} | 새 조합 오답 {g(f(lambda r:r['new'][1]))} | 비트 {g(f(lambda r:r['bits']['bundle']/r['n']))}", flush=True)
