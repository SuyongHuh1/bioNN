"""Open the circuit after a life and ask, for every pair never met: who should have answered, and what was there instead?"""
import sys
from battery import *
def look(job):
    name,arm,seed,ex = job; x = SIT[name](seed); mod = old if arm == 'whole' else sys.modules['net']; m = mod.Local(x['A'],x['G'],x['width'],seed,**{**x['net'],**ex}); drive(m,x['ep'],random.Random(seed*7+2),**x['kw'])
    o,w = m.look(); A = m.A; T = dict(x['seen']+x['new']); B = m.bundles(); G = defaultdict(set); mine = defaultdict(set)
    for q,M in B.items():
        for a in M: mine[a].add(q)
    say = defaultdict(lambda: defaultdict(set)); own = Counter()
    for z,s in zip(o,w):
        ev = ((m.knobs['d1'],m.knobs['d2'])[z[2]] if 'd1' in m.knobs else (7,21)[z[2]],int(z[4]),int(z[5])); lit = s > (8 if z[0] >= A else 4)
        if z[0] >= A and lit: say[z[0]-A][int(z[3])].add(ev)
        elif z[0] < A: own['맞음' if T.get((int(z[0]),int(z[3]))) == ev else '거짓'] += 1; own['켜진 거짓'] += lit and T.get((int(z[0]),int(z[3]))) != ev
    R = Counter(); n = len(x['new'])
    for (a,g),e in x['new']:
        r = m.read(a,g); V = [say[q][g] for q in mine[a]]; good = any(e in v for v in V); bad = any(v-{e} for v in V)
        k = '맞음' if r == {(e[0],str(e[1]),str(e[2]))} else '묶음이 없음' if not mine[a] else '묶음이 그 맥락을 모름' if not good and not bad else '묶음이 틀리게만 앎' if not good else '맞는 말과 틀린 말이 같이 있음'
        R[k] += 1
    false = sum(1 for q in say for g in say[q] for e in say[q][g] if not any(T.get((a,g)) == e for a in B[q])); tot = sum(len(v) for q in say for v in say[q].values())
    ctx = [len(say[q]) for q in B]; pure = [max(Counter(x['grp'][a] for a in M).values())/len(M) for M in B.values()]; big = sorted((len(M) for M in B.values()),reverse=True)
    return {**{k:100*v/n for k,v in R.items()},'묶음':len(B),'단서마다 묶음':sum(map(len,B.values()))/A,'묶음이 아는 맥락':st.mean(ctx) if ctx else 0,'한 무리 비율':100*st.mean(pure) if pure else 0,'묶음 크기 중앙':st.median(big) if big else 0,'묶음의 거짓 %':100*false/max(1,tot),'제 접점 맞음':own['맞음'],'제 접점 거짓':own['거짓'],'그중 켜짐':own['켜진 거짓']}
def show(names, arms, seeds, ex2={}):
    J = [(n,a,s,ex2.get(a,{})) for n in names for a in arms for s in seeds]
    with ProcessPoolExecutor(2) as ex: Z = list(ex.map(look,J))
    for n in names:
        print('\n'+n); rows = [[z for j,z in zip(J,Z) if j[0] == n and j[1] == a] for a in arms]; keys = list(dict.fromkeys(k for r in rows for z in r for k in z))
        print(' '*30+''.join(f'{a:>10s}' for a in arms))
        for k in keys: print(f'  {k:26s}'+''.join(f"{st.mean(z.get(k,0) for z in r):10.1f}" for r in rows))
if __name__ == '__main__': show(['기준','붐빔 (1~6틱마다)','늘 같은 방해가 따라옴','무리 40개','맥락이 셋뿐','때가 흔들림 ±4틱','맥락에 따라 무리가 다름','단서 30%가 무리를 옮김'],['whole','free'],range(2))
