"""Q3-One and what is left of it, side by side, on worlds neither has seen. argv: seed, first lot"""
from trim import *; from life1 import *; from lifelong import ll
draw = load('lots3','bioF7Q3One/lots.py').draw
def lot(j): w,s = j; return grow1((w,{},s))
def sit(j): n,s = j; x = SIT[n](s); t = {a:b for a,b in x['net'].items() if a in ('d1','d2','by')}; m = One(x['A'],x['G'],s,**{**t,**(ROUGH1 if 'fail' in x['net'] else {})}); drive(m,x['ep'],random.Random(s*7+2),**x['kw']); r = score(m,x); t = Table(x['ep']); return r['new'],r['seen'],100*st.mean(t.new(*p) == e for p,e in x['new']),sum(m.bits().values())/len({(a,g) for a,g,*_ in x['ep']})
def rest(j):
    s,k,W_,n_ = j; x = world1(s,**W_); X = {p:{(d,str(b),str(y)) for d,b,y in e} for p,e in x['T'].items()}; m = One(x['A'],x['G'],s,**{**ROUGH1,**k}); drive1(m,x['ep'],random.Random(s*7+2)); m.nap(n_); return st.mean(100*st.mean(m.read(*p) == X[p] for p in P) for P in x['kinds'].values() if P),sum(m.bits().values())/len(x['met'])
import gc
def job(j): w,f,a = j; gc.collect(); use(w); return globals()[f](a)
def both(f, A): R = list(EX.map(job,[(w,f,a) for w in ('one','trim') for a in A])); return R[:len(A)],R[len(A):]
ci = lambda x: f'{np.mean(x):+.2f} ± {1.96*np.std(x,ddof=1)/len(x)**.5:.2f}'
def line(n, a, b): print(f'{n:26s}',' '.join(f'{st.mean(x):6.1f}→{st.mean(y):5.1f}' for x,y in zip(zip(*a),zip(*b))),flush=True)
if __name__ == '__main__':
    lo,L = int(sys.argv[1]),int(sys.argv[2]); S = lambda n: range(lo,lo+n); EX = ProcessPoolExecutor(2)
    for n,k in (('한 삶, 거친 소자',{}),('한 삶, 이상적인 소자',dict(rho=0,offs=0,spread=0,shake=0,fail=0))):
        a,b = both('life1',[(s,k,'one',{}) for s in S(12)]); print('==',n); [print(f"  {q:20s} {st.mean(r[q] for r in a):6.1f} → {st.mean(r[q] for r in b):6.1f}") for q in a[0]]; print('  평균의 짝 차이',ci([y['전체 평균']-x['전체 평균'] for x,y in zip(a,b)]),flush=True)
    t = list(EX.map(life1,[(s,{},'table',{}) for s in S(12)])); print('  무제한 표',round(st.mean(r['전체 평균'] for r in t),1))
    J = [(draw(i),5000+i) for i in range(L,L+100)]; a,b = both('lot',J); c = list(EX.map(grow,[(w,dict(sum=0),s) for w,s in J])); d = np.array([y['new']-x['new'] for x,y in zip(a,b)]); e = np.array([y['new']-x['new'] for x,y in zip(c,b)])
    print(f"== 뽑은 세계 100개: 새 Choir {st.mean(r['new'] for r in c):.1f} One {st.mean(r['new'] for r in a):.1f} Trim {st.mean(r['new'] for r in b):.1f} | Trim−One {ci(d)} 최악 {d.min():+.0f} | Trim−Choir {ci(e)} 최악 {e.min():+.0f} | 겪은 {st.mean(r['seen'] for r in c):.1f} {st.mean(r['seen'] for r in a):.1f} {st.mean(r['seen'] for r in b):.1f} | 비트 중앙 {np.median([r['비트'] for r in a]):.0f} → {np.median([r['비트'] for r in b]):.0f}",flush=True)
    print('== 원래 시험들')
    for r_ in ('rule','none'): line('거짓 30% '+r_,*both('lie',[(s,.3,r_,{}) for s in S(6)]))
    line('바뀌고 한 번',*both('turn',[(s,512,{}) for s in S(6)])); line('예외 1·2·3·4, 보통 1',*both('odd',[(s,{}) for s in S(6)]))
    for c_ in ((0,0,0,0),(2,0,0,0),(4,0,0,0),(2,2,0,0),(2,0,.5,.1)): line(f'전달 {c_} 1·2·4·8번',*both('core2',[(s,*c_,{}) for s in S(6)]))
    for q in ((1024,8,4,'rule',0),(4096,8,4,'rule',0),(1024,8,64,'rule',0),(64,128,4,'rule',0),(1024,8,4,'none',0)): a,b = both('bundle',[(s,*q,{}) for s in S(4)]); line(f'묶음 {q[:4]} 정답·새·비트',*[[(r['seen'],r['new'],r['bits']) for r in z] for z in (a,b)])
    print('== 한 삶, 다른 크기와 쉼과 배선 (평균, 비트)')
    for n,k,W_,e in [('쉼 14',{},{},14),('단서 4096, 쉼 14',{},dict(A=4096),14),('무리 32',{},dict(K=32),2),('맥락 64',{},dict(A=256,G=64),2),('ρ .05',dict(rho=.05),{},2),('ρ .1',dict(rho=.1),{},2),('ρ .15',dict(rho=.15),{},2),('ρ .2',dict(rho=.2),{},2)]: line(n,*both('rest',[(s,k,W_,e) for s in S(4)]))
    for c_ in (.1,.3): a,b = both('ll',[(s,c_,{}) for s in S(4)]); print(f'평생 거짓 {c_}',*[n+' '+'/'.join(f'{st.mean(r[i][z] for r in y):.0f}' for i in range(4)) for y in (a,b) for z,n in enumerate(('굳은','켜진','첫 기억'))],flush=True)
    print('== 스물아홉 상황'); J = [(n,s) for n in SIT for s in S(3)]; a,b = both('sit',J); V = lambda z: '무너짐' if z[0] < 60 and z[2] < 5 else '버팀' if z[2]-z[0] <= 5 else '약해짐' if z[2]-z[0] <= 20 else '무너짐'; C_ = [Counter(),Counter()]
    for i,n in enumerate(SIT):
        z = [[st.mean(q) for q in zip(*x[3*i:3*i+3])] for x in (a,b)]; [c.update([V(y)]) for c,y in zip(C_,z) if not n.startswith('두 얼굴')]; print(f'{n:30s} 표 {z[0][2]:5.1f} | 새 {z[0][0]:5.1f} → {z[1][0]:5.1f} | 겪은 {z[0][1]:5.1f} → {z[1][1]:5.1f} | 비트 {z[0][3]:5.1f} → {z[1][3]:5.1f} {V(z[1])}')
    print(*map(dict,C_))
