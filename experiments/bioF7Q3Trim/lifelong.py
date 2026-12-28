"""Groups 4, then 8, then 12, then 12 with nothing new, in a world that lies."""
from exams import *
def ll(j):
    s,c,k = j; r = random.Random(s*31+9); G = 8; f = {(q,g):event(r) for q in range(12) for g in range(G)}; A = 768; m = One(A,G,s,**k); out = []
    for stage in (range(4),range(4,8),range(8,12),range(8,12)):
        P = [(a,g) for a in range(A) if a//64 in stage for g in range(G) if r.random() < .6 for _ in range(r.randint(1,3))]; r.shuffle(P); drive(m,[(a,g,event(r) if r.random() < c else f[a//64,g],None) for a,g in P],random.Random(s+len(out))); q=m.count()
        out.append((q['굳음'],q['켜짐'],100*st.mean(m.read(a,g) == {(f[a//64,g][0],str(f[a//64,g][1]),str(f[a//64,g][2]))} for a in range(256) for g in range(G)),sum(m.bits().values())))
    return out
