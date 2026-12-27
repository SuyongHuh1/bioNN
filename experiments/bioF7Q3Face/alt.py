"""For every wrong new pair: was there anywhere a bundle that says it right, and does the cue's own experience prefer that one?"""
from face import *
for n in ('맥락에 따라 무리가 다름','두 얼굴, 맥락 32'):
  for ln in (0,1):
    c = Counter(); N = 0
    for seed in (0,1):
        x = SIT[n](seed); m = Local(x['A'],x['G'],x['width'],seed,line=ln); drive(m,x['ep'],random.Random(seed*7+2)); T = dict(x['seen']+x['new']); met = {p for p,_ in x['seen']}; o,w = m.look(); B = m.bundles(); mine = defaultdict(set); say = defaultdict(lambda: defaultdict(set))
        for q,M in B.items():
            for a in M: mine[a].add(q)
        for z,s in zip(o,w):
            if z[0] >= m.A and s > 8: say[int(z[0])-m.A][int(z[3])].add(((7,21)[z[2]],int(z[4]),int(z[5])))
        fit = lambda a,q: sum((1 if T[a,h] in say[q][h] else -1) for h in range(x['G']) if (a,h) in met and say[q][h]); N += len(x['new'])
        for (a,g),e in x['new']:
            r = m.read(a,g)
            if not r or r == {(e[0],str(e[1]),str(e[2]))}: continue
            have = max([fit(a,q) for q in mine[a]],default=-9); good = max([fit(a,q) for q in B if e in say[q][g] and q not in mine[a]],default=-99); c['맞게 말하는 묶음이 아예 없음' if good == -99 else '있고 겪은 것과도 더 맞음 (못 옮김)' if good > have else '있으나 겪은 것으로는 못 가림 (같음)' if good == have else '있으나 겪은 것은 지금 묶음 편'] += 1
    print(f'{n} line={ln}',' | '.join(f'{k} {100*v/N:.1f}%' for k,v in c.most_common()))
