"""For each wrong answer: what did each bundle of this cue say, how strongly was it held, and what had the cue itself written down?"""
from battery import *
def look(name, seed=0, extra={}, show=6):
    x = SIT[name](seed); m = Local(x['A'],x['G'],x['width'],seed,**{**x['net'],**extra}); drive(m,x['ep'],random.Random(seed*7+2),**x['kw']); o,w = m.look(); con = defaultdict(list)
    for z,s in zip(o,w): con[z[0],z[3]].append(((m_d(x)[z[2]],int(z[4]),int(z[5])),round(float(s),1)))
    B = m.bundles(); K = Counter(); n = 0
    for part in ('seen','new'):
        for (a,g),e in x[part]:
            r = m.read(a,g)
            if r == {(e[0],str(e[1]),str(e[2]))}: K[part,'맞음'] += 1; continue
            M = m.members(a); say = {q:[(c == e,s) for c,s in con[m.A+q,g] if s > 8] for q in M}; right = [M[q] for q in M if any(z for z,_ in say[q])]; wrong = [M[q] for q in M if any(not z for z,_ in say[q])]; own = [(c == e,s) for c,s in con[a,g]]
            K[part,('여럿이 비김' if len(r) > 1 else '틀린 답' if r else '침묵')+f' | 맞게 말한 묶음 {"있음" if right else "없음"} 틀리게 말한 묶음 {"있음" if wrong else "없음"} | 제 접점 맞는 것 {"있음" if any(z for z,_ in own) else "없음"}'] += 1
            if n < show and part == 'seen': n += 1; print('  ',a,g,'묶음(세기, 구성원, 말하는 것):',[(q,round(M[q],1),len(B[q]),say[q]) for q in M],'제 접점',own)
    T = Counter(p for p,_ in K.elements()); print(name); [print(f'   {p} {100*v/T[p]:.1f}% {k}') for (p,k),v in K.most_common(12)]; print('   단서마다 묶음 수',Counter(len(m.members(a)) for a in range(m.A)).most_common(6),'묶음의 맥락 수',Counter(len({z[3] for z,s in zip(o,w) if z[0] == m.A+q and s > 8}) for q in B).most_common(9),'크기',sorted(map(len,B.values()))[-12:],m.ev())
def m_d(x): return (x['net'].get('d1',7),x['net'].get('d2',21))
if __name__ == '__main__': [look(n) for n in ('단서 30%가 무리를 옮김','맥락에 따라 무리가 다름')]
