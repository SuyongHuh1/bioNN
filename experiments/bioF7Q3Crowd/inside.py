"""Open the circuit after a crowded life. What stood where the right answer should have been, and where do false contacts come from?"""
from worlds import *
def g(j):
    w,kn,s = j; x = make(s,w); kn = dict(kn); m = Local(x['A'],x['G'],x['width'],s,**{**NEW,**kn}); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); T = dict(x['seen']+x['new'])
    if w.get('move') or w.get('exc'): pass
    o,w_ = m.look(); B = m.bundles(); mine = defaultdict(set); say = defaultdict(lambda: defaultdict(set)); own = defaultdict(lambda: defaultdict(float)); k = Counter((a,g_) for a,g_,*_ in x['ep']); last = {}
    for a,g_,e,*_ in x['ep']: last[a,g_] = e
    for q,M in B.items():
        for a in M: mine[a].add(q)
    for z,v in zip(o,w_):
        e = ((7,21)[z[2]],int(z[4]),int(z[5]))
        if z[0] >= m.A: 
            if v > 8: say[int(z[0])-m.A][int(z[3])].add(e)
        else: own[int(z[0]),int(z[3])][e] = max(own[int(z[0]),int(z[3])][e],float(v))
    C_ = Counter(); O = Counter()
    for p_,d in own.items():
        for e,v in d.items(): O['맞음' if last.get(p_) == e else '거짓','켜짐' if v > 4 else '꺼짐'] += 1
    for name,P in (('겪은',x['seen']),('새',x['new'])):
        for p_,e in P:
            r = m.read(*p_); ok = r == {(e[0],str(e[1]),str(e[2]))}; V = [say[q][p_[1]] for q in mine[p_[0]]]; good = any(e in v for v in V); bad = any(v-{e} for v in V); od = own.get(p_,{}); f_own = any(v > 4 and z != e for z,v in od.items()); t_own = any(v > 4 and z == e for z,v in od.items())
            k_ = '맞음' if ok else ('제 거짓 접점이 먼저 답함' if f_own and r and not r <= {(z[0],str(z[1]),str(z[2])) for v in V for z in v} else '묶음 없음' if not mine[p_[0]] else '묶음이 틀리게만 앎' if bad and not good else '묶음끼리 말이 갈림' if bad and good else '묶음이 그 맥락을 모름' if not good else '그 밖')
            C_[name,k_] += 1
    fw = sum(1 for q in B for g_ in say[q] for e in say[q][g_] if sum(T.get((a,g_)) == e for a in B[q]) < .5*len(B[q])); tw = sum(len(v) for q in B for v in say[q].values()); n = {'겪은':len(x['seen']),'새':len(x['new'])}
    return {**{f'{a} {b}':100*v/n[a] for (a,b),v in C_.items()},**{f'제 접점 {a} {b}':v for (a,b),v in O.items()},'묶음':len(B),'단서마다 묶음':sum(map(len,B.values()))/m.A,'묶음의 거짓 말 %':100*fw/max(1,tw)}
def show(cols, S):
    J = [(w,kn,s) for _,w,kn in cols for s in S]
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(g,J)); N = len(S); Z = [R[N*i_:N*i_+N] for i_ in range(len(cols))]
    keys = sorted({k for r in R for k in r},key=lambda k:(k.startswith('묶음의') or k in ('묶음','단서마다 묶음'),k.startswith('제'),k.startswith('새'),k)); print(' '*28+''.join(f'{n:>13s}' for n,_,_ in cols)); [print(f'{k:28s}'+''.join(f"{st.mean(r.get(k,0) for r in z):13.1f}" for z in Z)) for k in keys]
if __name__ == '__main__':
    show([(n+(' 붐빔' if c else ''),{**w,'gap':0 if c else 2},{}) for n,w in (('기준',{}),('옮김',dict(move=.3)),('두얼굴',dict(faces=1)),('우연',dict(chance=.2))) for c in (0,1)],range(3))
