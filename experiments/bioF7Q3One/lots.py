"""A hundred worlds drawn by lot, and the seven the line has always been measured in, against Q3-Choir with branches."""
from exams import *
from lot import draw
def go(j):
    arm,kind,i,k = j; w = draw(i) if kind == 'lot' else i[0]; s = 5000+i if kind == 'lot' else i[1]; return grow((w,dict(sum=0),s)) if arm == 'choir' else grow1((w,k,s))
if __name__ == '__main__':
    lo,N,s0,M = map(int,sys.argv[1:5]); ci = lambda x: f'{np.mean(x):+.2f} ± {1.96*np.std(x,ddof=1)/len(x)**.5:.2f}'
    J = [('lot',i) for i in range(lo,lo+N)]+[('key',(w,s)) for w in KEY.values() for s in range(s0,s0+M)]
    with ProcessPoolExecutor(2) as ex: R = {a:list(ex.map(go,[(a,q,i,{}) for q,i in J],chunksize=2)) for a in ('choir','one')}
    a,b = ([r['new'] for r in R[x][:N]] for x in ('choir','one')); d = np.array(b)-a; print(f"뽑은 세계 {N}개 | 새 조합 Choir {np.mean(a):.1f} 하나 {np.mean(b):.1f} 짝 차이 {ci(d)} 최악 {d.min():+.0f} | 겪은 것 {np.mean([r['seen'] for r in R['choir'][:N]]):.1f} → {np.mean([r['seen'] for r in R['one'][:N]]):.1f} | 비트 중앙값 {np.median([r['비트'] for r in R['one'][:N]]):.1f}")
    [print('  나빠진',f'{d[i]:+.0f}',{x:y for x,y in draw(lo+int(i)).items() if y != DEF[x]}) for i in np.argsort(d)[:4]]
    for n,k in enumerate(KEY): z = slice(N+n*M,N+(n+1)*M); print(f"{k:10s} 새 {st.mean(r['new'] for r in R['choir'][z]):.1f} → {st.mean(r['new'] for r in R['one'][z]):.1f} | 겪은 {st.mean(r['seen'] for r in R['choir'][z]):.1f} → {st.mean(r['seen'] for r in R['one'][z]):.1f}")
