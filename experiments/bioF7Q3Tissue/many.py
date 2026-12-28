"""The twenty-nine situations."""
from tissue import *
def one_(j):
    n,s,k = j; x = SIT[n](s); m = Tissue(x['A'],x['G'],s,**{**{a:b for a,b in x['net'].items() if a in ('d1','d2','by')},**k}); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); r = score(m,x); t = Table(x['ep']); return r['new'],r['seen'],100*st.mean(t.new(*p) == e for p,e in x['new']),r['굳음'],r['켜짐']
if __name__ == '__main__':
    S = range(int(sys.argv[1]),int(sys.argv[1])+int(sys.argv[2])); C_ = Counter()
    with ProcessPoolExecutor(2) as ex: R = list(ex.map(one_,[(n,s,{}) for n in SIT for s in S]))
    for i,n in enumerate(SIT):
        z = [st.mean(q) for q in zip(*R[i*len(S):(i+1)*len(S)])]; k = '무너짐' if z[0] < 60 and z[2] < 5 else '버팀' if z[2]-z[0] <= 5 else '약해짐' if z[2]-z[0] <= 20 else '무너짐'; C_[k] += not n.startswith('두 얼굴'); print(f'{n:34s} 새 {z[0]:5.1f} (표 {z[2]:5.1f}) 겪은 {z[1]:5.1f} 굳은 세포 {z[3]:5.1f} 켜진 {z[4]:4.0f} {k}')
    print(dict(C_))
