"""The twenty-nine situations of Q3-Many."""
from exams import *
def one1(j):
    n,s,k,arm = j; x = SIT[n](s); t = {a:b for a,b in x['net'].items() if a in ('d1','d2','by')}; rough = dict(spread=.3,shake=.3,fail=.1) if 'fail' in x['net'] else {}; m = One(x['A'],x['G'],s,**{**t,**(rough if arm else {}),**k}) if arm else Tissue(x['A'],x['G'],s,**{**t,'sum':0}); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); r = score(m,x); t = Table(x['ep']); return r['new'],r['seen'],100*st.mean(t.new(*p) == e for p,e in x['new']),sum(m.bits().values())/len({(a,g) for a,g,*_ in x['ep']}) if arm else 0
def verdict(z): return '무너짐' if z[0] < 60 and z[2] < 5 else '버팀' if z[2]-z[0] <= 5 else '약해짐' if z[2]-z[0] <= 20 else '무너짐'
if __name__ == '__main__':
    S = range(int(sys.argv[1]),int(sys.argv[1])+int(sys.argv[2])); C_ = [Counter(),Counter()]
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(one1,[(n,s,{},a) for n in SIT for a in (0,1) for s in S]))
    for i,n in enumerate(SIT):
        z = [[st.mean(q) for q in zip(*R[(2*i+a)*len(S):(2*i+a+1)*len(S)])] for a in (0,1)]; [C_[a].update([verdict(z[a])]) for a in (0,1) if not n.startswith('두 얼굴')]; print(f'{n:30s} 표 {z[1][2]:5.1f} | Choir(가지) 새 {z[0][0]:5.1f} 겪 {z[0][1]:5.1f} {verdict(z[0])} | 하나 새 {z[1][0]:5.1f} 겪 {z[1][1]:5.1f} 비트 {z[1][3]:5.1f} {verdict(z[1])}')
    print(*map(dict,C_))
