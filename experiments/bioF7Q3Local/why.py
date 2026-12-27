"""30% of outcomes are something else: which contact is at fault, over the last quarter of life."""
from run import *
def see(job):
    seed,kw = job; X = world(seed,512,8,4,.6,'rule'); T = X['truth']; m = Local(512,8,64,seed,**kw); Y = dict(X,truth=old.base.Liar(T,.3,seed),times={k:8 for k in X['times']}); n = 8*len(X['times'])*11.5; c = [0]; K = Counter(); M = Counter(); P = random.Random(seed).sample(list(X['times']),300)
    def eye():
        o,w = m.look(); own = defaultdict(list); q = defaultdict(list)
        for x,s in zip(o,w): (own[x[0],x[3]] if x[0] < 512 else q[x[0]-512,x[3]]).append(((7,21)[x[2]],str(x[4]),str(x[5]),round(float(s),1)))
        for a,g in P:
            t = T[a,g]; r = m.read(a,g); b = L.member(m.m,int(a)); mw = L.memberw(m.m,int(a)); M[round(mw)] += 1
            if r == {t}: K['맞음'] += 1; continue
            O = own[int(a),int(g)]; Q = q[b,int(g)] if b >= 0 else []; good = [s for *z,s in O if tuple(z) == t]; badw = [s for *z,s in O if tuple(z) != t]; qg = [s for *z,s in Q if tuple(z) == t]
            K[('여럿이 비김' if len(r) > 1 else '틀린 답' if r else '침묵')+' | 묶음 '+('없음' if b < 0 else f'듦 {round(mw)}, 맞는 접점 '+('꺼짐/없음' if not qg or max(qg) <= 8 else '켜짐'))+f" | 제 접점: 맞는 것 {max(good) if good else '-'} 틀린 것 {max(badw) if badw else '-'}"] += 1
    marks = {int(n*(.74+.25*i/20)) for i in range(20)}
    class Eye:
        def step(s,*k,**q):
            m.step(*k,**q); c[0] += 1
            if c[0] in marks: eye()
    live([Eye()],Y,seed,lambda i: m.nap()); N = sum(K.values()); print(seed,kw,'맞음 %.1f'%(100*K['맞음']/N),'| 단서–묶음 세기 분포',{k:round(100*v/N) for k,v in sorted(M.items())},m.ev())
    for k,v in K.most_common(12)[1:]: print('   %.1f%%'%(100*v/N),k)
if __name__ == '__main__': see((0,{})); see((0,dict(born=5,mstep=1)))
