"""Healthy circuits pass, planted faults are caught, and both races are replayed by adding charge step by step."""
from run import *
S = [0,0]; R = Counter()
for A,G,K,rule,width,exc in [(128,8,4,'rule',32,.1),(48,8,48,'none',32,0),(32,32,4,'rule',32,0),(96,8,4,'mix',32,0)]:
    X = world(3,A,G,K,.6,rule,exc=exc); m = Local(A,G,width,3); L.replay(m.m,1); bad = []
    def chk(i):
        m.nap(1); bad.extend(audit(m))
        for a in range(A):
            for g in range(G): S[0] += 1; S[1] += L.slow(m.m,a,g)
    live([m],X,3,chk); e = m.ev(); R['같음'] += e['경주 같음']; R['다름'] += e['다름']; print(rule,'검수',bad or '통과','| 묶음',len(m.bundles()),'제 접점',m_ := weigh(m,1)['직접'])
print('묶는 경주, 채워지는 틱:',dict(R)); print(f'답하는 경주, 전하를 쌓아 나온 답이 같음: {S[1]}/{S[0]}')
class Fake:
    def __init__(s,o,w,b): s.o,s.w,s.b,s.A = o,w,b,m.A
    def look(s): return s.o,s.w
    def bundles(s): return s.b
o,w = m.look(); b = m.bundles(); q = np.flatnonzero(o[:,0] >= m.A)[0]
def f1(o,w,b): w[0] = 99
def f2(o,w,b): o[0,3] = -1
def f3(o,w,b): o[1] = o[0]
def f4(o,w,b): i = next(i for i in range(len(o)) if sum(o[:,1] == o[i,1]) > 1); o[i,5] = (o[i,5]+1)%8
def f5(o,w,b): i = next(i for i in range(len(o)) if sum((o[:,1] == o[i,1])&(o[:,2] == o[i,2])) > 1); o[i,3] = (o[i,3]+1)%8
def f6(o,w,b): del b[int(o[q,0])-m.A]
for i,f_ in enumerate([f1,f2,f3,f4,f5,f6],1): x = (o.copy(),w.copy(),dict(b)); f_(*x); r = audit(Fake(*x)); print(f'고장 {i}','잡음' if r else '놓침',r[:1])
