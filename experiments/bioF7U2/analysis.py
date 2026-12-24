import csv,sys,math
from collections import defaultdict
pre=sys.argv[1] if len(sys.argv)>1 else ''
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-4.5*s,a+4.5*s
def out(n,t,c,z=0,lo=False):
    g=(c[2]<z,c[1]>z) if lo else (c[1]>z,c[2]<z);print(f'{n} {t}: {c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]','지지' if g[0] else '기각' if g[1] else '미결')
P=defaultdict(dict);F='own_better all_better all_worse touched'.split()
for r in csv.DictReader(open(pre+'probe.csv')):
    for f in F:P[r['depth'],int(r['limit']),r['pick'],f][r['seed']]=float(r[f])*(1 if f=='touched' else 100)
print('수정 하나의 효과 (겪던 경험이 나아짐 %, 전체가 나아짐 %, 전체가 나빠짐 %, 흔든 경험 수 /32)')
for d in('d4','d8'):
    for l in(128,1024,4096):
        for p in('signal','flipped','random','quiet'):print(f'{d} {l:5d} {p:8s}',' '.join(f'{sum(P[d,l,p,f].values())/len(P[d,l,p,f]):6.1f}' for f in F))
V=defaultdict(lambda:defaultdict(list))
for r in csv.DictReader(open(pre+'cases.csv')):V[r['depth'],r['arm'],int(r['limit'])][r['seed']].append((100*int(r['whole'])/int(r['of']),100*float(r['lines']),int(r['edits'])))
print('배움 (통째 %, 줄 %, 만점 회로, 남긴 수정)')
for d in('d4','d8'):
    for a in('loud','quiet','flipped','nosignal','random'):
        for l in(1024,4096):v=[q for x in V[d,a,l].values() for q in x];print(f'{d} {a:8s} {l:5d} {sum(q[0] for q in v)/len(v):5.1f} {sum(q[1] for q in v)/len(v):5.1f} {sum(q[0]==100 for q in v)}/{len(v)} {sum(q[2] for q in v)/len(v):.0f}')
def pd(d,l,a,b,f):A,B=P[d,l,a,f],P[d,l,b,f];return ci([A[k]-B[k] for k in A if k in B])
print('판정 (시드 짝차, %p)')
for d in('d4','d8'):
    out(1,f'{d} 겪던 경험이 나아짐: 신호 - 뒤집음',pd(d,4096,'signal','flipped','own_better'))
    out(2,f'{d} 전체가 나빠짐: 신호 - 아무 연결 (>30)',pd(d,4096,'signal','random','all_worse'),30)
    out(3,f'{d} 전체가 나아짐: 조용한 신호 - 아무 연결, 1024회',pd(d,1024,'quiet','random','all_better'))
    m=lambda a:{s:sum(q[0] for q in v)/len(v) for s,v in V[d,a,4096].items()}
    for n,b,t in((4,'random','아무 연결'),(5,'flipped','뒤집음'),(6,'nosignal','조용함만'),(7,'loud','U1의 신호')):A,B=m('quiet'),m(b);out(n,f'{d} 배움: 조용한 신호 - {t}',ci([A[k]-B[k] for k in A]))
