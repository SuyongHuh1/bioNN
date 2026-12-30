"""python3 confirm.py spice 첫시드 개수 결과.pkl | python3 confirm.py fast 첫시드 개수"""
import sys, os, pickle; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path.insert(0,str(H)); from analog import *; from concurrent.futures import ProcessPoolExecutor; import importlib.util as u
sp = u.spec_from_file_location('q3lives',H/'lives.py'); M = u.module_from_spec(sp); sp.loader.exec_module(M); NAME = M.NAME
def one(s): a = Analog(s); r,_,x = M.live(s,a); b = M.live(s)[0]; return dict(seed=s,spice=r,base=b,table={n:x['고친 표',n] for n in NAME if ('고친 표',n) in x},log=dict(a.log),n=dict(a.n))
def quick(s): return M.live(s)[0],M.live(s,Analog(s,2))[0],M.live(s,None,1)[0]
mean = lambda R,n: np.mean([r[n] for r in R if n in r])
def gap(A, B, n): d = np.array([a[n]-b[n] for a,b in zip(A,B) if n in a and n in b]); r = np.random.default_rng(0); b = [r.choice(d,len(d)).mean() for _ in range(5000)]; return f'{d.mean():+.1f} [{np.percentile(b,2.5):+.1f}, {np.percentile(b,97.5):+.1f}]'
def tell(R):
    print('삶',len(R),'| SPICE를 부른 수',sum(sum(r['n'].values()) for r in R))
    for n,k in (('SPICE','spice'),('원래 회로 (C++)','base'),('고친 표','table')): print(f'{n:16s}',' | '.join(f'{q} {mean([r[k] for r in R],q):.1f}' for q in NAME),'| 옛것만 겪음이 90을 넘은 삶',sum(r[k].get(NAME[1],100) >= 90 for r in R))
    print('SPICE − 원래:',' | '.join(f"{q} {gap([r['spice'] for r in R],[r['base'] for r in R],q)}" for q in NAME)); print('삶마다 (옛것만 겪음) SPICE',[round(r['spice'].get(NAME[1],-1)) for r in R]); print('                    원래',[round(r['base'].get(NAME[1],-1)) for r in R])
    W = np.array([w for r in R for w in r['log']['쓰기']],float); e = W[:,4]-W[:,3]; Q = np.array([w for r in R for w in r['log']['경주']],float); K = np.array([w for r in R for w in r['log']['비율']],float); print(f"쓰기 {len(W)}번: 목표와의 차 평균 {e.mean():+.4f} 흩어짐 {e.std():.4f}, 95%가 {np.percentile(abs(e),95):.3f} 안 | 경주 {len(Q)}번: 식과 같은 세포 {100*(Q[:,0]==Q[:,1]).mean():.1f}%, 때의 차 {np.abs(Q[:,2]-Q[:,3]).mean():.3f}틱 | 비율 {len(K)}번: 차의 평균 {np.abs(K[:,2]-K[:,0]).mean():.4f}, {np.abs(K[:,3]-K[:,1]).mean():.4f}")
if __name__ == '__main__':
    lo,n = map(int,sys.argv[2:4])
    with ProcessPoolExecutor(os.cpu_count()) as ex:
        if sys.argv[1] == 'spice':
            R = []
            for r in ex.map(one,range(lo,lo+n)): R.append(r); pickle.dump(R,open(sys.argv[4],'wb'))
            tell(R)
        else:
            Z = list(ex.map(quick,range(lo,lo+n))); A,B,S = zip(*Z); print('삶',n)
            for k,R in (('원래 회로 (C++)',A),('소자의 흠을 넣은 빠른 모형',B),('비율만 저항으로',S)): print(f'{k:20s}',' | '.join(f'{q} {mean(R,q):.1f}' for q in NAME),'| 90을 넘은 삶',f'{100*np.mean([r.get(NAME[1],100) >= 90 for r in R]):.0f}%')
            print('빠른 모형 − 원래:',' | '.join(f'{q} {gap(B,A,q)}' for q in NAME))
