"""Where does a wrong own contact that hides a right bundle come from?"""
from why import *
def trace(job):
    arm,seed,kw = job; W = world(seed,512,8,4,.6,'rule'); T = W['truth']; n = Counter(); log = {}
    class M(make(arm,**kw)):
        def _add(s,k,hv): log[k] = [('되가져옴' if s.by_leave else '묶음이 조용할 때 새로' if k[2] in s.bun else '묶이기 전'), s.t]; super()._add(k,hv)
        by_leave = False
        def _leave(s,a): s.by_leave = True; super()._leave(a); s.by_leave = False
    m = M((7,21),(1,1),0,seed,64); L = dict(W,truth=base.Liar(T,.3,seed),times={k:8 for k in W['times']}); up = Counter(); mv = m._move_w
    old = m.step; seen = {}
    def step(*k,**q):
        r = old(*k,**q)
        for x in m.str.keys()-seen.keys():
            if x[2][0] != 'Q':
                a = x[2]; g = m.cells[x[0]]['g'][x[1]]; seen[x] = log[x][0] if x in log and log[x][1] == m.t-1 and log[x][0] == '되가져옴' else ('묶음이 답하는데' if m.via(a,g) else '묶음이 조용할 때') if a in m.bun else '묶이기 전'
        for x in [x for x in seen if x not in m.str]: del seen[x]
        return r
    m.step = step; live([m],L,seed,lambda i: base.check(m)); m.rest(1); ans = lambda k: (k[1],m.cells[k[0]]['b'],m.cells[k[0]]['y'])
    for a,g in W['times']:
        bad = [k for k in m._of(a,g) if m.sure(k) and ans(k) != T[a,g]]
        if bad and any(ans(k) == T[a,g] for k in m.via(a,g)): n['가림'] += 1; n[f"{seen.get(bad[0],'정리 중')} (세기 {m.str[bad[0]][0]:.2f})"] += 1
    return {k:100*v/len(W['times']) for k,v in n.items()}
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as ex:
        for a in ('none','fixed','heat'):
            K = Counter(); 
            for c in ex.map(trace,[(a,s,{}) for s in range(4)]):
                for k,v in c.items(): K[k] += v/4
            print(ARMS[a], '|', ' | '.join(f'{k} {v:.2f}' for k,v in K.most_common(9)), flush=True)
