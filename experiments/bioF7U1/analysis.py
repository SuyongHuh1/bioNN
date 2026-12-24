import csv,sys,math
from collections import defaultdict
V=defaultdict(lambda:defaultdict(list));H=defaultdict(dict)
for r in csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')):H[r['depth'],r['arm'],r['seed'],r['wiring'],r['task']][int(r['limit'])]=(100*int(r['whole'])/int(r['of']),100*float(r['lines']),int(r['edits']))
for (d,a,s,w,t),h in H.items():
    for l in h:V[d,a,l][s].append(h[l])
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-4.5*s,a+4.5*s
m=lambda d,a,l:{s:sum(q[0] for q in v)/len(v) for s,v in V[d,a,l].items()}
for d,a in dict.fromkeys((k[0],k[1]) for k in V):
    for l in (0,128,1024,4096,16384):
        v=[q for x in V[d,a,l].values() for q in x]
        if v:print(f"{d} {a:7s} {l:6d} 통째 {sum(q[0] for q in v)/len(v):5.1f} 줄 {sum(q[1] for q in v)/len(v):5.1f} 만점 {sum(q[0]==100 for q in v)}/{len(v)} 수정 {sum(q[2] for q in v)/len(v):.0f}")
def out(n,t,c,z=0,lo=False):
    g=(c[2]<z,c[1]>z) if lo else (c[1]>z,c[2]<z);print(f'{n} {t}: {c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]','지지' if g[0] else '기각' if g[1] else '미결')
def d(n,t,D,a,b,l,z=0,l2=None):
    A,B=m(D,a,l),m(D,b,l2 or l);out(n,t,ci([A[k]-B[k] for k in A]),z)
print('판정 (통째로 맞힌 장면, 시드 짝차, %p)')
d(1,'d4 안쪽까지 - 읽기만, 16384회','d4','merged','fixed',16384)
d(2,'d4 안쪽까지 - 읽기만, 4096회','d4','merged','fixed',4096)
d(2,'d8 안쪽까지 - 읽기만, 4096회','d8','merged','fixed',4096)
d(3,'d4 신호 - 아무 연결, 16384회','d4','merged','random',16384)
d(3,'d8 신호 - 아무 연결, 4096회','d8','merged','random',4096)
d(4,'d4 묶음이 읽음 - 줄마다 따로, 4096회','d4','merged','lines',4096)
A,B,C,E=[m('d4',a,l) for a,l in(('merged',16384),('merged',4096),('fixed',16384),('fixed',4096))];out(5,'d4 4096회 뒤 더 오른 양, 안쪽까지 - 읽기만',ci([A[k]-B[k]-C[k]+E[k] for k in A]))
out(6,'d4 안쪽까지, 16384회 (<95, 아직 다 배우지 못함)',ci(list(A.values())),95,True)
