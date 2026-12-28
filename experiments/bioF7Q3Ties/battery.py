"""One circuit, one setting, many kinds of life. Beside it a table that keeps every experience and is free to compare all of them."""
import random, sys, statistics as st
from concurrent.futures import ProcessPoolExecutor
from net import *
REAL = dict(fail=.1,shake=.3,spread=.3,lose=.05,off=.01,rho=.001)
def drive(m, ep, r, gap=(4,19), jitter=1, noise=.25, hum=None, pair=0, naps=5, by=9):
    F = defaultdict(lambda:[set(),set(),set(),set()]); t = 30; marks = set(); n = len(ep); i = 0; last = None
    while i < n:
        group = [ep[i]]
        if pair and i+1 < n and r.random() < pair and ep[i+1][0] != ep[i][0]: group.append((ep[i+1][0],ep[i][1],ep[i+1][3] and ep[i+1][3](ep[i][1]) or ep[i+1][2],None))
        for a,g,(d,b,y),*_ in group:
            j = r.randint(-jitter,jitter); F[t][0].add(a); F[t][1].add(g); F[t+d+j][2].add(b); F[t+d+j+by][3].add(y)
        k = int(noise)+(r.random() < noise%1)
        for _ in range(k): q = t+r.randint(1,30); b,y = hum or (r.randrange(16),r.randrange(8)); F[q][2].add(b); F[q+by][3].add(y)
        for z in range(len(group)):
            if naps and (i+z)*naps//n != (i+z+1)*naps//n: marks.add(t+3)
        t += r.randint(*gap); i += len(group)
    bad = []
    for i in range(t+90):
        x = F.pop(i,None); m.step(*x) if x else m.step()
        if i in marks: m.nap(1)
    if naps: m.nap(1)
class Table:
    """Remembers every experience, newer ones count more. For a pair never met it asks the cues that agree with this one elsewhere."""
    def __init__(s, ep):
        s.w = defaultdict(Counter)
        for a,g,e,*_ in ep:
            c = s.w[a,g]
            for k in c: c[k] *= .7
            c[e] += 1
        s.top = {p:c.most_common(1)[0][0] for p,c in s.w.items()}; s.by = defaultdict(dict); s.at = defaultdict(set)
        for (a,g),e in s.top.items(): s.by[a][g] = e; s.at[g,e].add(a)
    def seen(s,a,g): return s.top.get((a,g))
    def new(s,a,g):
        c = Counter(x for h,e in s.by[a].items() for x in s.at[h,e] if x != a); v = Counter()
        for x,k in c.items():
            if k >= 2 and g in s.by[x]:
                foe = sum(1 for h,e in s.by[a].items() if h in s.by[x] and s.by[x][h] != e)
                if k-2*foe > 0: v[s.by[x][g]] += k-2*foe
        return v.most_common(1)[0][0] if v else None
def event(r, D=(7,21), nb=16, ny=8): return (r.choice(D),r.randrange(nb),r.randrange(ny))
def base(seed, A=512, G=8, K=4, frac=.6, sizes=None, D=(7,21), nb=16, ny=8, times=(1,2,3,4), rule=None):
    r = random.Random(seed*7+1); grp = [i%K for i in range(A)] if not sizes else [k for k,s in enumerate(sizes) for _ in range(round(s*A))][:A]; grp += [0]*(A-len(grp)); r.shuffle(grp); f = {(k,g):event(r,D,nb,ny) for k in range(max(grp)+1) for g in range(G)}
    if rule: rule(r,f)
    T = {(a,g):f[grp[a],g] for a in range(A) for g in range(G)}; n = {p:r.choice(times) for p in T if r.random() < frac}; ep = [(a,g,T[a,g],None) for (a,g),c in n.items() for _ in range(c)]; r.shuffle(ep)
    return dict(A=A,G=G,ep=ep,T=T,grp=grp,f=f,seen=[(p,T[p]) for p in n],new=[(p,e) for p,e in T.items() if p not in n],width=64,kw={},net={},r=r)
def S(name): return lambda fn: SIT.setdefault(name,fn)
SIT = {}
S('기준')(base)
@S('지연이 짧음 (5, 12틱)')
def _(s): x = base(s,D=(5,12)); x['net'] = dict(d1=5,d2=12,by=6); x['kw'] = dict(by=6); return x
@S('지연이 김 (12, 40틱)')
def _(s): x = base(s,D=(12,40)); x['net'] = dict(d1=12,d2=40,by=15); x['kw'] = dict(by=15); return x
@S('때가 흔들림 ±2틱')
def _(s): x = base(s); x['kw'] = dict(jitter=2); return x
@S('때가 흔들림 ±4틱')
def _(s): x = base(s); x['kw'] = dict(jitter=4); return x
@S('붐빔 (1~6틱마다)')
def _(s): x = base(s); x['kw'] = dict(gap=(1,6)); return x
@S('한산함 (40~100틱마다)')
def _(s): x = base(s); x['kw'] = dict(gap=(40,100)); return x
@S('몇몇 단서만 자주')
def _(s):
    x = base(s); r = x['r']; rank = list(range(512)); r.shuffle(rank); w = [1/(k+1) for k in rank]; pairs = [p for p,_ in x['seen']]; n = len(x['ep']); more = r.choices(pairs,[w[p[0]] for p in pairs],k=n-len(pairs)); x['ep'] = [(a,g,x['T'][a,g],None) for a,g in pairs+more]; r.shuffle(x['ep']); return x
@S('무리 크기가 다름 (60·25·10·5%)')
def _(s): return base(s,sizes=(.6,.25,.1,.05))
@S('무리 40개')
def _(s): x = base(s,K=40); x['width'] = 64; return x
@S('절반이 똑같은 무리들')
def _(s):
    def rule(r,f):
        for g in range(4):
            for k in (1,3): f[k,g] = f[k-1,g]
    return base(s,rule=rule)
@S('맥락에 따라 무리가 다름')
def _(s):
    x = base(s); r = x['r']; g2 = list(x['grp']); r.shuffle(g2); T = {(a,g):x['f'][(x['grp'] if g < 4 else g2)[a],g] for a,g in x['T']}; x['ep'] = [(a,g,T[a,g],None) for a,g,*_ in x['ep']]; x['seen'] = [(p,T[p]) for p,_ in x['seen']]; x['new'] = [(p,T[p]) for p,_ in x['new']]; return x
@S('단서 30%가 무리를 옮김')
def _(s):
    x = base(s); r = x['r']; mv = {a:(x['grp'][a]+r.randrange(1,4))%4 for a in range(512) if r.random() < .3}; T = {(a,g):x['f'][mv.get(a,x['grp'][a]),g] for a,g in x['T']}; late = [(p[0],p[1],T[p],None) for p,_ in x['seen'] for _ in range(2)]; r.shuffle(late); x['ep'] += late; x['seen'] = [(p,T[p]) for p,_ in x['seen'] if p[0] in mv]; x['new'] = [(p,T[p]) for p,_ in x['new'] if p[0] in mv]; return x
@S('무리를 하나씩 차례로 (첫 무리만 잼)')
def _(s): x = base(s); x['ep'].sort(key=lambda e: x['grp'][e[0]]); x['seen'] = [(p,e) for p,e in x['seen'] if x['grp'][p[0]] == 0]; x['new'] = [(p,e) for p,e in x['new'] if x['grp'][p[0]] == 0]; return x
@S('아주 오래 반복 (15배)')
def _(s): return base(s,times=(15,30,45,60))
@S('방해가 많음 (경험마다 셋)')
def _(s): x = base(s); x['kw'] = dict(noise=3); return x
@S('늘 같은 방해가 따라옴')
def _(s): x = base(s); x['kw'] = dict(noise=1,hum=(3,5)); return x
@S('단서 둘이 함께 옴 (30%)')
def _(s): x = base(s); T = x['T']; x['ep'] = [(a,g,e,(lambda h,a=a: T[a,h])) for a,g,e,_ in x['ep']]; x['kw'] = dict(pair=.3); return x
@S('결과가 여덟 가지뿐')
def _(s): return base(s,nb=2,ny=2)
@S('맥락이 셋뿐')
def _(s): return base(s,G=3)
@S('맥락이 예순넷')
def _(s): return base(s,A=128,G=64)
@S('결과가 70:30으로 갈림')
def _(s):
    x = base(s,times=(4,6,8,10)); r = x['r']; alt = {p:event(r) for p in x['T']}; x['ep'] = [(a,g,e if r.random() < .7 else alt[a,g],None) for a,g,e,_ in x['ep']]; return x
@S('다 자란 뒤 새 단서가 세 번씩')
def _(s):
    x = base(s); r = x['r']; young = set(range(400,512)); old = [e for e in x['ep'] if e[0] not in young]; few = [(a,g,x['T'][a,g],None) for a in young for g in r.sample(range(8),3)]; r.shuffle(few); x['ep'] = old+few; done = {(a,g) for a,g,*_ in few}; x['seen'] = [(p,x['T'][p]) for p in done]; x['new'] = [((a,g),x['T'][a,g]) for a in young for g in range(8) if (a,g) not in done]; return x
@S('쉬지 않음')
def _(s): x = base(s); x['kw'] = dict(naps=0); return x
@S('실제에 가까운 소자')
def _(s): x = base(s); x['net'] = dict(REAL); return x
def swap(s, real):
    x = base(s); r = x['r']; f2 = {(k,g):event(r) for k in range(4) for g in (2,5)}; T = {(a,g):f2.get((x['grp'][a],g),e) for (a,g),e in x['T'].items()}; late = [(p[0],p[1],T[p],None) for p,_ in x['seen']]; r.shuffle(late); x['ep'] += late; x['seen'] = [(p,T[p]) for p,_ in x['seen'] if p[1] in (2,5)]; x['new'] = [(p,T[p]) for p,_ in x['new'] if p[1] in (2,5)]; x['net'] = dict(REAL) if real else {}; return x
SIT['규칙 넷에 하나가 바뀌고 한 번 뒤'] = lambda s: swap(s,0); SIT['  같은 일, 실제에 가까운 소자'] = lambda s: swap(s,1)
@S('예외 10%')
def _(s): x = base(s); r = x['r']; T = {p:event(r) if r.random() < .1 else e for p,e in x['T'].items()}; x['ep'] = [(a,g,T[a,g],None) for a,g,*_ in x['ep']]; x['seen'] = [(p,T[p]) for p,_ in x['seen']]; x['new'] = [(p,T[p]) for p,_ in x['new'] if T[p] == x['T'][p]]; return x
@S('여러 가지가 한꺼번에')
def _(s):
    """Uneven groups, a few cues dominate, 5% exceptions, 10% chance outcomes, much noise, uneven crowding, rough devices."""
    x = base(s,K=6,sizes=(.4,.2,.15,.1,.1,.05)); r = x['r']; T = {p:event(r) if r.random() < .05 else e for p,e in x['T'].items()}; w = [1/(1+k)**.7 for k in range(512)]; r.shuffle(w); P = [p for p,_ in x['seen']]; more = r.choices(P,[w[p[0]] for p in P],k=2*len(P)); x['ep'] = [(a,g,T[a,g] if r.random() > .1 else event(r),None) for a,g in P+more]; r.shuffle(x['ep'])
    x['seen'] = [(p,T[p]) for p in P]; x['new'] = [(p,T[p]) for p,_ in x['new'] if T[p] == x['T'][p]]; x['kw'] = dict(noise=1,gap=(2,16),naps=8); x['net'] = dict(REAL); return x
def faces(G,times):
    def f(s): x = base(s,G=G,times=times); r = x['r']; g2 = list(x['grp']); r.shuffle(g2); T = {(a,g):x['f'][(x['grp'] if g < G//2 else g2)[a],g] for a,g in x['T']}; x['ep'] = [(a,g,T[a,g],None) for a,g,*_ in x['ep']]; x['seen'] = [(p,T[p]) for p,_ in x['seen']]; x['new'] = [(p,T[p]) for p,_ in x['new']]; return x
    return f
SIT['두 얼굴, 네 배 더 겪음'] = faces(8,(4,8,12,16)); SIT['두 얼굴, 맥락 16'] = faces(16,(1,2,3,4)); SIT['두 얼굴, 맥락 32'] = faces(32,(1,2,3,4))
import importlib.util
_s = importlib.util.spec_from_file_location('whole_net',H.parent/'bioF7Q3Whole'/'net.py'); old = importlib.util.module_from_spec(_s); _s.loader.exec_module(old)
DROP = dict(volt=1,rho=.02,leak=.001,off=.01,offs=.03)                                          # all four places sag, idle contacts leak, cells are uneven
REF = dict(DROP,ref=1)
BARE = dict(REF,early=1,copy=2,conf=1,fade=.25,hear=1,back=1.4,stay=1,tag=0,join=3.5,spare=1); OLD = dict(BARE,tire=.125,n=1); PREV = dict(OLD,claim=1,mineok=1,path=2,most=2,n=2); LAST = dict(PREV,mineok=0,ref=2,one=0,judge=1); FLOOR = dict(LAST,ref=3,level=.2); OWN = dict(FLOOR,sheet=.05,part_=1,pure=1,alone=2,rel=0,meek=0); NEW = dict(FLOOR,sheet=.03,rel=.7,least=.25,meek=1,pure=1,alone=2)      # n: ticks it listens either side of the expected moment
ARMS = dict(last=LAST,own=OWN,new=NEW)
def one(job):
    name,arm,seed,extra = job; x = SIT[name](seed); m = (old if arm == 'whole' else sys.modules['net']).Local(x['A'],x['G'],x['width'],seed,**{**x['net'],**ARMS.get(arm,{}),**extra}); drive(m,x['ep'],random.Random(seed*7+2),**x['kw']); tab = Table(x['ep']); f = lambda P,g: 100*sum(map(g,P))/max(1,len(P)); rd = {p:m.read(*p) for p,_ in x['seen']+x['new']}
    w = (old if arm == 'whole' else sys.modules['net']).weigh(m,len({(a,g) for a,g,*_ in x['ep']})); hit = lambda q: rd[q[0]] == {(q[1][0],str(q[1][1]),str(q[1][2]))}
    return dict(seen=f(x['seen'],hit),new=f(x['new'],hit),wrong=f(x['new'],lambda q: bool(rd[q[0]]) and not hit(q)),tseen=f(x['seen'],lambda q: tab.seen(*q[0]) == q[1]),tnew=f(x['new'],lambda q: tab.new(*q[0]) == q[1]),twrong=f(x['new'],lambda q: tab.new(*q[0]) not in (None,q[1])),bits=w['비트'],q=w['묶음'],none=m.ev()['자리 없음'])
def sweep(names, arms, seeds, extra={}, ex=None):
    out = {}
    for n in names:
        for a in arms:
            R = list(ex.map(one,[(n,a,s,extra) for s in seeds])); f = lambda k: st.mean(r[k] for r in R); out[n,a] = R
            print(f"{n:22s}"+(f" [{a}]" if len(arms) > 1 else '')+f" | 겪은 것 {f('seen'):5.1f} (표 {f('tseen'):5.1f}) | 새 조합 {f('new'):5.1f}, 틀림 {f('wrong'):4.1f} (표 {f('tnew'):5.1f}, {f('twrong'):4.1f}) | 비트 {f('bits'):4.1f} 묶음 {f('q'):.0f} 자리 없음 {f('none'):.0f}",flush=True)
    return out
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2]); arms = sys.argv[3].split(',') if len(sys.argv) > 3 else ['whole','many']
    with ProcessPoolExecutor(2) as ex: sweep([n for n in SIT if len(sys.argv) < 5 or any(z in n for z in sys.argv[4].split(','))],arms,range(lo,lo+N),ex=ex)
