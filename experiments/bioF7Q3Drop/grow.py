"""Same drivers, larger circuit. New cues come a few at a time (about 64 in the air at once), or all mixed."""
import time
from battery import *
WID = {256:32,512:64,1024:64,2048:96,4096:128,8192:192,16384:256}
def world(A, s, move, mixed):
    x = base(s,A=A); r = x['r']; r2 = random.Random(s*7+3); at = list(range(A)); r2.shuffle(at); win = 1 if mixed else 64/A; key = lambda e: at[e[0]]/A*(1-win)+win*r2.random(); x['ep'].sort(key=key)
    if move:
        mv = {a:(x['grp'][a]+r.randrange(1,4))%4 for a in range(A) if r.random() < .3}; T = {(a,g):x['f'][mv.get(a,x['grp'][a]),g] for a,g in x['T']}; late = [(p[0],p[1],T[p],None) for p,_ in x['seen'] for _ in range(2)]; late.sort(key=key); x['ep'] += late; x['seen'] = [(p,T[p]) for p,_ in x['seen'] if p[0] in mv]; x['new'] = [(p,T[p]) for p,_ in x['new'] if p[0] in mv]
    return x
def life(j):
    A,s,move,mixed,kw,arm = j; x = world(A,s,move,mixed); t0 = time.time(); mod = old if arm == 'whole' else sys.modules['net']; m = mod.Local(A,8,WID[A],s,**kw); peak = [0]; nap = m.nap
    if arm != 'whole':
        def nap2(k=1): peak[0] = max(peak[0],L.widest(m.m,0)); nap(k)
        m.nap = nap2
    drive(m,x['ep'],random.Random(s*7+2),naps=max(5,A//32)); hit = lambda P: 100*sum(m.read(*p) == {(e[0],str(e[1]),str(e[2]))} for p,e in P)/len(P); B = m.bundles(); w = mod.weigh(m,len({(a,g) for a,g,*_ in x['ep']}))
    return dict(seen=hit(x['seen']),new=hit(x['new']),peak=peak[0],big=max(map(len,B.values()),default=0),q=len(B),bits=w['비트'],none=m.ev()['자리 없음'],sec=time.time()-t0)
def show(name, js, ex):
    R = list(ex.map(life,js)); f = lambda k: st.mean(r[k] for r in R); print(f"{name:44s} 겪은 것 {f('seen'):5.1f} 새 조합 {f('new'):5.1f} | 가지에 최대 {f('peak'):4.0f} 묶음에 최대 {f('big'):5.0f} 묶음 {f('q'):4.0f} 비트 {f('bits'):4.1f} 자리 없음 {f('none'):.0f} ({f('sec'):.0f}초)",flush=True); return R
if __name__ == '__main__':
    lo,N = int(sys.argv[1]),int(sys.argv[2]); S = range(lo,lo+N); FIX = DROP; REF = dict(DROP,ref=1)
    with ProcessPoolExecutor(2) as ex:
        for A in (512,1024,2048,4096):
            for move in (0,1):
                for name,kw in (('강하 없음',dict(volt=1)),('고정 문턱',FIX),('기준 줄',REF)): show(f"단서 {A} {'옮김' if move else '기준'} · {name}",[(A,s,move,0,kw,'face') for s in S],ex)
        for A in (512,2048):
            for name,kw in (('고정 문턱',FIX),('기준 줄',REF)): show(f'단서 {A} 기준, 뒤섞여 들어옴 · {name}',[(A,s,0,1,kw,'face') for s in S],ex)
        for r in (.05,.1,.3):
            for name,kw in (('고정 문턱',FIX),('기준 줄',REF)): show(f'단서 2048 기준, ρ={r} · {name}',[(2048,s,0,0,dict(kw,rho=r),'face') for s in S],ex)
        show('단서 16384 기준 · 기준 줄 (시드 하나)',[(16384,lo,0,0,REF,'face')],ex)
