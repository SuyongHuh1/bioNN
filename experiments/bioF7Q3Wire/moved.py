"""Cues that changed groups. What do they hold, how far do they reach, and what do they answer?"""
from drawn import *
def look(j):
    i,k = j; w = draw(i); s = 5000+i; x = make(s,w); m = Tissue(x['A'],x['G'],s,**k); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); n = len(x['new']); r = Counter()
    f = lambda e: {(e[0],str(e[1]),str(e[2]))}
    for p,e in x['new']: o = m.read(*p); r['맞음' if o == f(e) else '침묵' if not o else '틀림'] += 100/n
    mv = {p[0] for p,_ in x['new']}; T = dict(x['seen']+x['new']); K = defaultdict(int); buf = (i_*64)(); fl = (f_*64)()
    for a in mv:
        z = Z.cells(m.m,a,buf,fl); K['가입'] += z/len(mv); K['팔'] += Z.arm(m.m,a)/len(mv)
        good = 0
        for c in range(z): 
            say = [(g,)+tuple(m_) for g,m_ in enumerate(Zword(m,buf[c])) if m_]; ok = sum(f((d,b,y)) == f(T[a,g]) for g,d,b,y in say if (a,g) in T); no = sum(f((d,b,y)) != f(T[a,g]) for g,d,b,y in say if (a,g) in T); K['맞는 세포' if ok > no else '틀린 세포'] += 1/len(mv); good |= ok > no and ok >= x['G']-2
        K['온전한 맞는 세포를 듦 %'] += 100*good/len(mv)
    return {**r,**K,'굳음':m.count()['굳음']}
def Zword(m,c):
    o = (i_*(3*64))(); Z.words(m.m,c,o); return [(o[3*g],o[3*g+1],o[3*g+2]) if o[3*g] else None for g in range(m.G)]
if __name__ == '__main__':
    P = [i for i in range(60) if draw(i)['move']]; D = {i:draw(i) for i in P}; P = sorted(P,key=lambda i:-D[i]['A'])[:6]
    with ProcessPoolExecutor(2) as ex:
        for v,k in eval(sys.argv[1]):
            R = list(ex.map(look,[(i,k) for i in P])); ks = sorted({a for r in R for a in r}); print(f'{v:10s}',' | '.join(f'{a} {st.mean(r.get(a,0) for r in R):.1f}' for a in ks),flush=True)
