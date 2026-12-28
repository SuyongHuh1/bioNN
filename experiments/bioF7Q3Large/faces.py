"""Two faces. For every pair never met and not answered right: what had the cue lived through, which bundles did it keep, how strongly, and did a better one exist?"""
from worlds import *
def g(j):
    w,kn,s = j; x = make(s,{**w,'faces':1}); kn = dict(kn); m = Local(x['A'],x['G'],x['width'],s,**{**NEW,**kn}); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); T = dict(x['seen']+x['new']); H = x['G']//2; met = {p for p,_ in x['seen']}; tab = Table(x['ep'])
    o,w_ = m.look(); B = m.bundles(); say = defaultdict(lambda: defaultdict(set)); C_ = Counter(); TT = Counter(); W_ = defaultdict(list)
    for z,v in zip(o,w_):
        if z[0] >= m.A and v > 8: say[int(z[0])-m.A][int(z[3])].add(((7,21)[z[2]],int(z[4]),int(z[5])))
    mem = [{q:v for q,v in m.members(a).items() if v > 4} for a in range(m.A)]
    def ev(a,q,R): d = [T[a,h] in say[q][h] for h in R if (a,h) in met and say[q][h]]; return sum(d),len(d)-sum(d)
    n = len(x['new']); okT = 0
    for (a,g_),e in x['new']:
        r = m.read(a,g_)
        if r == {(e[0],str(e[1]),str(e[2]))}: continue
        half = range(H) if g_ < H else range(H,2*H); k = sum((a,h) in met for h in half); tk = tab.new(a,g_) == e; okT += tk; before = dict(C_); M = mem[a]; good = [q for q in M if e in say[q][g_]]; bad = [q for q in M if say[q][g_] and e not in say[q][g_]]
        fit = lambda q: (lambda u,v: u-v)(*ev(a,q,range(2*H))); have = max(map(fit,M),default=-9); best = max((fit(q) for q in B if e in say[q][g_] and q not in M),default=-99)
        if k == 0: C_['1 그 얼굴에서 겪은 것이 없음'] += 1
        elif good and bad:
            sg,sb = max(M[q] for q in good),max(M[q] for q in bad); C_['2 맞는·틀린 묶음에 함께 듦: '+('틀린 쪽이 더 셈' if sb > sg+.01 else '세기 같음' if sb > sg-.01 else '맞는 쪽이 더 셈')] += 1; q = max(bad,key=lambda q:M[q]); u,v = ev(a,q,half); W_['그 틀린 묶음의 그 얼굴 증거 찬성'].append(u); W_['반대'].append(v)
        elif bad: C_['3 틀린 묶음에만 듦: '+('더 맞는 묶음이 밖에 있음' if best > have else '밖에 있으나 증거가 같음' if best == have else '밖의 것이 증거가 못함' if best > -99 else '맞는 묶음이 아예 없음')] += 1
        elif not M: C_['4 묶음 없음'] += 1
        else: C_['5 묶음이 그 맥락을 모름'] += 1
        key = next(k_ for k_ in C_ if C_[k_] != before.get(k_,0)); TT[key] += tk
    return {**{k:100*v/n for k,v in C_.items()},**{k+' (표는 맞힘)':100*v/n for k,v in TT.items()},'가운데 표는 맞힌 것':100*okT/n,**{'  '+k:st.mean(v) for k,v in W_.items() if v}}
def show(cols, S):
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(g,[(w,k,s) for _,w,k in cols for s in S])); N = len(S)
    Z = [R[N*i_:N*i_+N] for i_ in range(len(cols))]; keys = sorted({k for r in R for k in r},key=lambda k:(k.startswith('  '),k)); print(' '*44+''.join(f'{n:>12s}' for n,_,_ in cols)); [print(f'{k:44s}'+''.join(f"{st.mean(r.get(k,0) for r in z):12.1f}" for z in Z)) for k in keys]
if __name__ == '__main__': show([('8맥락',{},{}),('붐빔',dict(gap=0),{}),('맥락 16',dict(G=16),{}),('무리 8',dict(K=8),{}),('네 배',dict(often=4),{}),('밤 20',dict(naps=20),{})],range(3))
