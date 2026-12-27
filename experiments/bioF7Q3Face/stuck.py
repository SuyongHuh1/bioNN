"""A cue whose own experience prefers another bundle, yet it stays. Is the evidence still there as contacts of its own?"""
from face import *
for n in ('맥락에 따라 무리가 다름','두 얼굴, 맥락 32'):
    c = Counter(); times = defaultdict(list)
    for seed in (0,1):
        x = SIT[n](seed); m = Local(x['A'],x['G'],x['width'],seed,line=1,mine=1); drive(m,x['ep'],random.Random(seed*7+2)); T = dict(x['seen']+x['new']); k = Counter((a,g) for a,g,*_ in x['ep']); o,w = m.look(); B = m.bundles(); mine = defaultdict(set); say = defaultdict(lambda: defaultdict(set)); own = {}
        for q,M in B.items():
            for a in M: mine[a].add(q)
        for z,s in zip(o,w):
            e = ((7,21)[z[2]],int(z[4]),int(z[5]))
            if z[0] >= m.A and s > 8: say[int(z[0])-m.A][int(z[3])].add(e)
            elif z[0] < m.A and T.get((int(z[0]),int(z[3]))) == e: own[int(z[0]),int(z[3])] = float(s)
        fit = lambda a,q: sum((1 if T[a,h] in say[q][h] else -1) for h in range(x['G']) if (a,h) in k and say[q][h])
        for a in range(m.A):
            if not mine[a]: continue
            have = max(fit(a,q) for q in mine[a]); best = max(fit(a,q) for q in B)
            if best <= have: c['지금 묶음이 가장 맞음'] += 1; continue
            c['더 맞는 묶음이 있음'] += 1
            for h in range(x['G']):
                if (a,h) in k and not any(T[a,h] in say[q][h] for q in mine[a]) and any(say[q][h] for q in mine[a]): s = own.get((a,h)); z = '살아 있음' if s and s > 4 else '꺼짐' if s else '지워짐'; c['  반대 증거 '+z] += 1; times[z].append(k[a,h])
    print(n,dict(c),{z:f'평균 {st.mean(v):.1f}번 겪음' for z,v in times.items()})
