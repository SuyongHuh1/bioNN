import csv,sys,math
from collections import defaultdict
R=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')));V=defaultdict(lambda:defaultdict(list))
C=defaultdict(dict)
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
    for a in ('flick','any','out','harden'):
        for l in (0,128,1024,4096,16384):
            v=[q for x in V[d,a,l].values() for q in x]
            if v:print(f"{d} {a:7s} {l:6d} 정확도 {sum(q[0] for q in v)/len(v):5.1f} 만점 {sum(q[0]==100 for q in v)}/{len(v)} 수정 {sum(q[1] for q in v)/len(v):.0f}")
def d(n,t,D,a,la,b,lb,z=0):
    A,B=m(D,a,la),m(D,b,lb);c=ci([A[k]-B[k] for k in A]);print(f'{n} {t}: {c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]','지지' if c[1]>z else '기각' if c[2]<z else '미결')
print('판정 (시드 짝차, %p)')
for D in ('d4','d8'):
    d(1,D+' 켜고끄기 - 굳힘 (4096회)',D,'flick',4096,'harden',4096)
    d(3,D+' 신호 - 아무 곳 (16384회)',D,'flick',16384,'any',16384)
    d(4,D+' 안쪽까지 - 출력만 (16384회)',D,'flick',16384,'out',16384)
    c=ci(list(m(D,'flick',16384).values()));print(f'2 {D} 켜고끄기 정확도 (>95, 16384회): {c[0]:.1f} [{c[1]:.1f}, {c[2]:.1f}]','지지' if c[1]>95 else '기각' if c[2]<95 else '미결')
