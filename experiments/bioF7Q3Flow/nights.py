"""Bundles now teach each other. If nothing new comes for many nights, does what is false spread?"""
from battery import *
def one_(j):
    n,s,c = j; x = SIT[n](s); m = Local(x['A'],x['G'],x['width'],s,**x['net']); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); R = []
    for k in (0,6,24,60):
        for _ in range(k-(R[-1][0] if R else 0)): m.nap(1)
        rd = lambda P: 100*sum(m.read(*p) == {(e[0],str(e[1]),str(e[2]))} for p,e in P)/len(P); R.append((k,rd(x['seen']),rd(x['new']),len(m.bundles())))
    return R
if __name__ == '__main__':
    lo = int(sys.argv[1]); N = int(sys.argv[2]); names = ['기준','늘 같은 방해가 따라옴','예외 10%','맥락에 따라 무리가 다름','단서 30%가 무리를 옮김','여러 가지가 한꺼번에']; J = [(n,s,1) for n in names for s in range(lo,lo+N)]
    with ProcessPoolExecutor(2) as ex: Z = list(ex.map(one_,J))
    for n in names: r = [z for j,z in zip(J,Z) if j[0] == n]; print(f'{n:16s}',' | '.join(f"{r[0][k][0]:2d}밤 뒤 겪은 것 {st.mean(q[k][1] for q in r):5.1f} 새 조합 {st.mean(q[k][2] for q in r):5.1f} 묶음 {st.mean(q[k][3] for q in r):3.0f}" for k in range(4)),flush=True)
