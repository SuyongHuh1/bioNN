import csv,sys,math
from collections import defaultdict
R=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')));V=defaultdict(lambda:defaultdict(list));C=defaultdict(dict)
for r in R:C[r['depth'],r['arm'],r['seed'],r['wiring'],r['task']][int(r['limit'])]=(100*int(r['right'])/int(r['of']),int(r['edits']))
for (d,a,s,w,t),h in C.items():
    last=(None,0)
    for l in (0,128,1024,4096,16384):
        if l in h:last=h[l]
        elif last[0]!=100:continue      # 다 맞혀 멈춘 회로는 그 값으로 남긴다
        V[d,a,l][s].append(last)
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-4.5*s,a+4.5*s
m=lambda d,a,l:{s:sum(q[0] for q in v)/len(v) for s,v in V[d,a,l].items()}
for d in ('d4','d8'):
    for a in ('L13','one','four','always','local','crowd'):
        for l in (1024,4096,16384):
            v=[q for x in V[d,a,l].values() for q in x]
            if v:print(f"{d} {a:7s} {l:6d} 정확도 {sum(q[0] for q in v)/len(v):5.1f} 만점 {sum(q[0]==100 for q in v)}/{len(v)} 수정 {sum(q[1] for q in v)/len(v):.0f}")
def out(n,t,c,z=0):print(f'{n} {t}: {c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]','지지' if c[1]>z else '기각' if c[2]<z else '미결')
def d(n,t,D,a,b,l,z=0):
    A,B=m(D,a,l),m(D,b,l);out(n,t,ci([A[k]-B[k] for k in A]),z)
print('판정 (시드 짝차, %p)')
for D in ('d4','d8'):out(1,D+' 이웃마다, 16384회 정확도 (>95)',ci(list(m(D,'local',16384).values())),95)
for D in ('d4','d8'):d(2,D+' 이웃마다 - L13, 4096회 (>-5)',D,'local','L13',4096,-5)
for D in ('d4','d8'):d(3,D+' 네 곳 - L13, 4096회',D,'four','L13',4096)
d(4,'d4 달라졌을 때만 셈 - 늘 셈 (네 곳), 4096회','d4','four','always',4096)
d(5,'d4 드물게 나섬 - 모두 나섬 (열여섯 곳), 4096회','d4','local','crowd',4096)
