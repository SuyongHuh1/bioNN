"""Two faces: contexts 0-3 follow one grouping, 4-7 another. For each bundle, context by context: for what share of its members is it right?"""
from battery import *
def faces(seed=0, extra={}, name='맥락에 따라 무리가 다름', top=14):
    x = SIT[name](seed); m = Local(x['A'],x['G'],x['width'],seed,**extra); drive(m,x['ep'],random.Random(seed*7+2),**x['kw']); o,w = m.look(); B = m.bundles(); T = dict(x['seen']+x['new']); met = {p for p,_ in x['seen']}
    say = defaultdict(dict)
    for z,s in zip(o,w):
        if z[0] >= m.A and s > 8: say[z[0]-m.A][int(z[3])] = ((7,21)[z[2]],int(z[4]),int(z[5])),round(float(s))
    print('묶음 (구성원) | 맥락마다 맞는 구성원 % (겪은 구성원만 %) [세기]')
    for q in sorted(B,key=lambda q:-len(B[q]))[:top]:
        f = lambda M,g: round(100*sum(T[a,g] == say[q][g][0] for a in M)/max(1,len(M))); print(f'  {q:3d} ({len(B[q]):3d}) |',' '.join(f"{g}:{f(B[q],g):3d}({f([a for a in B[q] if (a,g) in met],g):3d})[{say[q][g][1]:2d}]" if g in say[q] else f'{g}:  -          ' for g in range(8)))
    ok = Counter()
    for a in range(m.A):
        M = m.members(a); one = {k:any(all(say[q].get(g) is None or say[q][g][0] == T[a,g] for g in r) and any(g in say[q] for g in r) for q in M) for k,r in (('앞',range(4)),('뒤',range(4,8)))}; ok[('앞 얼굴 묶음 '+('있음' if one['앞'] else '없음'),'뒤 얼굴 묶음 '+('있음' if one['뒤'] else '없음'))] += 1
    print('단서마다 두 얼굴을 맞게 말하는 묶음이 있나',{' / '.join(k):v for k,v in ok.items()})
if __name__ == '__main__': faces(0)
