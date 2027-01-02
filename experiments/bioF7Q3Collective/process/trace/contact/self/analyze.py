"""python3 analyze.py env4.csv env0.csv ...: 등록한 판정. 시드 대응 재표집 10,000회"""
import csv,sys,collections
import numpy as np
R=collections.defaultdict(dict)
for f in sys.argv[1:]:
    for r in csv.DictReader(open(f)): R[r['env'],r['arm'],int(r['mult']),int(r['structure'])][int(r['seed'])]=r
rng=np.random.default_rng(20270102)
def v(e,a,M,s,k): d=R[e,a,M,s]; return np.array([float(d[x][k]) for x in sorted(d)])
def ci(x): b=x[rng.integers(0,len(x),(10000,len(x)))].mean(1); return "%+.2f [%+.2f, %+.2f]"%tuple(100*q for q in (x.mean(),*np.quantile(b,[.025,.975])))
envs=list(dict.fromkeys(k[0] for k in R)); arms=('contact','k6','k4','self1')
for e in envs:
    print('==',e,'시드',len(R[e,'k6',16,0]))
    for M in (1,4,8,16):
        for a in arms:
            g=[100*v(e,a,M,s,'graph').mean() for s in (0,1,2,3)]; o=v(e,a,M,0,'S3E6')
            print(f"x{M:<2} {a:8} 네상황 {100*o.mean():6.2f} 완주 {(o>.9999).sum():3d} | 정확한 구조: 사슬 {g[0]:5.1f} 한쌍 {g[1]:5.1f} 무관 {g[2]:5.1f} 삼각형 {g[3]:5.1f} | 한번에 지킴 {100*v(e,a,M,0,'once').mean():5.1f} 섞은24 {100*v(e,a,M,0,'mix24').mean():5.1f}"+('' if a=='contact' else '  -contact '+ci(o-v(e,'contact',M,0,'S3E6'))))
