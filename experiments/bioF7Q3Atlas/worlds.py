"""One maker of worlds with every knob in the open, so that worlds can be walked along one axis or drawn by lot."""
from battery import *
DEF = dict(A=512,G=8,K=4,frac=.6,often=1,noise=.25,gap=2,jitter=1,naps=5,pair=0,move=0,faces=0,exc=0,chance=0,late=2)
GAP = {0:(1,6),1:(2,10),2:(4,19),3:(10,40)}
def make(s, w):
    w = {**DEF,**w}; x = base(s,A=w['A'],G=w['G'],K=w['K'],frac=w['frac'],times=tuple(max(1,round(t*w['often'])) for t in (1,2,3,4))); r = x['r']; A,G = w['A'],w['G']; g1 = x['grp']; g2 = g1
    if w['faces']: g2 = list(g1); r.shuffle(g2)
    T = {(a,g):x['f'][(g1 if g < G/2 else g2)[a],g] for a,g in x['T']}
    if w['exc']: T = {p:event(r) if r.random() < w['exc'] else e for p,e in T.items()}; 
    odd = {p for p,e in T.items() if e != x['f'][(g1 if p[1] < G/2 else g2)[p[0]],p[1]]}
    ep = [(a,g,T[a,g],None) for a,g,*_ in x['ep']]; mv = set()
    if w['move']:
        to = {a:(g1[a]+r.randrange(1,w['K']))%w['K'] for a in range(A) if r.random() < w['move']}; mv = set(to); T = {(a,g):x['f'][to[a],g] if a in to else e for (a,g),e in T.items()}; odd = {p for p in odd if p[0] not in to}
        late = [(p[0],p[1],T[p],None) for p,_ in x['seen'] for _ in range(w['late'])]; r.shuffle(late); ep += late
    if w['chance']: ep = [(a,g,event(r) if r.random() < w['chance'] else e,z) for a,g,e,z in ep]
    if w['pair']: ep = [(a,g,e,(lambda h,a=a: T[a,h])) for a,g,e,_ in ep]
    pick = lambda P: [(p,T[p]) for p,_ in P if not mv or p[0] in mv]
    x.update(ep=ep,seen=pick(x['seen']),new=[(p,e) for p,e in pick(x['new']) if p not in odd],kw=dict(noise=w['noise'],gap=GAP[w['gap']],jitter=w['jitter'],naps=w['naps'],pair=w['pair']),width=64 if w['A'] <= 1024 else 128); return x
def run(j):
    w,kn,s = j; x = make(s,w); kn = dict(kn); n = kn.pop('n',2); m = Local(x['A'],x['G'],x['width'],s,**{**NEW,**kn,'n':n}); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); tab = Table(x['ep']); f = lambda P,g: 100*sum(map(g,P))/max(1,len(P)); rd = {p:m.read(*p) for p,_ in x['seen']+x['new']}; hit = lambda q: rd[q[0]] == {(q[1][0],str(q[1][1]),str(q[1][2]))}
    return dict(seen=f(x['seen'],hit),new=f(x['new'],hit),wrong=f(x['new'],lambda q: bool(rd[q[0]]) and not hit(q)),tseen=f(x['seen'],lambda q: tab.seen(*q[0]) == q[1]),tnew=f(x['new'],lambda q: tab.new(*q[0]) == q[1]),bits=weigh(m,len({(a,g) for a,g,*_ in x['ep']}))['비트'])
def mean(R): return {k:st.mean(r[k] for r in R) for k in R[0]}
