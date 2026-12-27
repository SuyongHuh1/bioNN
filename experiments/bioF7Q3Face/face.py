"""Two faces: contexts of the first half follow one grouping, of the second half another. Whose word was believed when the answer was wrong?"""
from battery import *
def groups(x):
    """front and back group of every cue, read off the truth"""
    G = x['G']; T = dict(x['seen']+x['new']); f = {}; F = [f.setdefault(tuple(T[a,g] for g in range(G//2)),len(f)) for a in range(x['A'])]; f2 = {}; B = [f2.setdefault(tuple(T[a,g] for g in range(G//2,G)),len(f2)) for a in range(x['A'])]; return T,F,B
def look(job):
    name,arm,seed,ex = job; x = SIT[name](seed); mod = old if arm == 'whole' else sys.modules['net']; m = mod.Local(x['A'],x['G'],x['width'],seed,**{**x['net'],**ex}); drive(m,x['ep'],random.Random(seed*7+2),**x['kw']); T,F,K = groups(x); H = x['G']//2; met = {p for p,_ in x['seen']}
    o,w = m.look(); B = m.bundles(); mine = defaultdict(set); say = defaultdict(lambda: defaultdict(set))
    for q,M in B.items():
        for a in M: mine[a].add(q)
    for z,s in zip(o,w):
        if z[0] >= m.A and s > 8: say[z[0]-m.A][int(z[3])].add(((7,21)[z[2]],int(z[4]),int(z[5])))
    share = lambda q,L: Counter(L[a] for a in B[q]).most_common(1)[0]; kind = {}
    for q in B: kind[q] = (share(q,F)[1]/len(B[q]) > .85, share(q,K)[1]/len(B[q]) > .85)
    R = Counter(); n = len(x['new']); wrong = 0; ev = []; against = []
    for (a,g),e in x['new']:
        r = m.read(a,g)
        if not r or r == {(e[0],str(e[1]),str(e[2]))}: continue
        wrong += 1; bad = [q for q in mine[a] if say[q][g] and e not in say[q][g]]
        if not bad: R['묶음 탓이 아님'] += 1; continue
        q = max(bad,key=lambda q:len(B[q])); here,there = (F,K) if g < H else (K,F); half = range(H) if g < H else range(H,2*H); other = range(H,2*H) if g < H else range(H)
        same_here = here[a] == share(q,here)[0]; same_there = there[a] == share(q,there)[0]; R['다른 얼굴에서만 같은 무리' if same_there and not same_here else '두 얼굴 다 다른 무리' if not same_there and not same_here else '같은 무리인데 틀리게 앎'] += 1
        if same_there and not same_here:
            no = sum((a,h) in met and bool(say[q][h]) and T[a,h] not in say[q][h] for h in half); yes = sum((a,h) in met and T[a,h] in say[q][h] for h in other); ev.append(no); against.append(yes)
    c = Counter(('앞만 순수' if f and not b else '뒤만 순수' if b and not f else '둘 다 순수(조합)' if f and b else '섞임') for q,(f,b) in kind.items() for _ in B[q]); tot = sum(c.values())
    # a bundle pure in one face only: what does it do in the face where its members disagree?
    talk = [sum(bool(say[q][h]) for h in (range(H,2*H) if kind[q][0] else range(H)))/H for q in B if kind[q][0] != kind[q][1] and len(B[q]) > 3]
    return {'틀린 답 %':100*wrong/n,**{'  '+k:100*v/n for k,v in R.items()},'그때 겪은 반대 증거(맥락 수)':st.mean(ev) if ev else 0,'그때 겪은 찬성 증거(맥락 수)':st.mean(against) if against else 0,**{'단서가 든 묶음: '+k:100*v/tot for k,v in c.items()},'한 얼굴만 순수한 묶음이 남의 얼굴에서 말하는 맥락 %':100*st.mean(talk) if talk else 0}
def show(names, arms, seeds):
    J = [(n,a,s,e) for n in names for a,e in arms.items() for s in seeds]
    with ProcessPoolExecutor(2) as ex: Z = list(ex.map(look,J))
    for n in names:
        rows = [[z for j,z in zip(J,Z) if j[0] == n and j[1] == a] for a in arms]; keys = sorted({k for r in rows for z in r for k in z},key=lambda k:(k.startswith('한 얼굴'),k.startswith('단서가'),k.startswith('그때'),k.startswith('  '))); print('\n'+n+'\n'+' '*34+''.join(f'{a:>9s}' for a in arms))
        for k in keys: print(f'{k:34s}'+''.join(f"{st.mean(z.get(k,0) for z in r):9.1f}" for r in rows))
if __name__ == '__main__': show(['맥락에 따라 무리가 다름','두 얼굴, 네 배 더 겪음','두 얼굴, 맥락 16','두 얼굴, 맥락 32'],{'whole':{},'flow':dict(line=0),'face':{}},range(2))
