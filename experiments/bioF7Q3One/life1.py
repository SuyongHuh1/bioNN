"""One circuit, one life, everything in it. Four hidden groups; half of the contexts bring two things instead of one. One pair in twenty breaks its rule, one time in ten something else happens,
timing shakes, strangers pass by. Half way, two of eight contexts change for everybody and one cue in ten changes group. At three quarters, one cue in eight arrives for the first time and meets three contexts only.
The wires sag and the devices are rough throughout."""
from exams import *
from lifeworld import world1, drive1
ROUGH1 = dict(spread=.3,shake=.3,fail=.1)
def life1(j):
    s,k,arm,W_ = j
    if arm == 'choir': return choir_(j)
    x = world1(s,**W_); X = {p:{(d,str(b),str(y)) for d,b,y in e} for p,e in x['T'].items()}
    if arm == 'table': t = Table([(a,g,e) for a,g,e in x['ep']]); say = lambda p: ({(d,str(b),str(y)) for d,b,y in (t.seen(*p) if p in x['met'] else t.new(*p)) or ()},p in x['met']); ex = {}
    else:
        m = One(x['A'],x['G'],s,**{**ROUGH1,**k}); drive1(m,x['ep'],random.Random(s*7+2)); m.nap(2); say = lambda p: m.tell(*p); c = m.count(); n = len(x['met']); ex = {'비트':sum(m.bits().values())/n,'굳은 세포':c['굳음'],'켜진 세포':c['켜짐'],'최저 전압':c['최저 전압'],'접점':(c['제접점']+c['낱말']+c['가입'])/n}
    A_ = {p:say(p) for p in X}; r = {n:100*st.mean(A_[p][0] == X[p] for p in P) if P else float('nan') for n,P in x['kinds'].items()}; r['이름표'] = 100*st.mean(A_[p][1] == (p in x['met']) for p in X); r['전체 평균'] = st.mean(r[n] for n in x['kinds']); return {**r,**ex}
def choir_(j):
    s,k,arm,W_ = j; x = world1(s,**W_); m = Tissue(x['A'],x['G'],s,**{'sum':0,'spread':.3,'shake':.3,'fail':.1}); drive1(m,x['ep'],random.Random(s*7+2)); m.nap(2); X = {p:{(d,str(b),str(y)) for d,b,y in e} for p,e in x['T'].items()}; r = {n:100*st.mean(m.read(*p) == X[p] for p in P) for n,P in x['kinds'].items()}; r['전체 평균'] = st.mean(r.values()); return r
ARMS1 = [('하나',{},'one'),('이상적인 소자, 강하 없음',dict(rho=0,offs=0,spread=0,shake=0,fail=0),'one'),('놓지 않음',dict(lose=0),'one'),('안 울려도 안 샘',dict(fade=0,doubt=0),'one'),('문턱이 안 처짐',dict(ref=0),'one'),('Choir',{},'choir'),('무제한 표',{},'table')]
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2]); S = range(lo,lo+N)
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(life1,[(s,k,a,{}) for _,k,a in ARMS1 for s in S]))
    G_ = [R[i:i+N] for i in range(0,len(R),N)]; print(f"{'':20s}",*[f'{v:>14s}' for v,*_ in ARMS1],sep=' | ')
    for q in R[0]: print(f'{q:20s}',*[f"{st.mean(r[q] for r in g):14.1f}" if q in g[0] else ' '*14 for g in G_],sep=' | ')
