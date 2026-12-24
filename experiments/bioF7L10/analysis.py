import csv,sys,math
from collections import defaultdict
R=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'recall.csv')));V=defaultdict(dict)
for r in R:
    for m in 'steps full near corr speed'.split():V[r['task'],r['rule'],int(r['gen']),m][r['seed']]=float(r[m])
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-3.5*s,a+3.5*s
def d(t,a,b,m,ga=0,gb=0):
    A,B=V[t,a,ga,m],V[t,b,gb,m];return ci([A[k]-B[k] for k in A])
def one(t,a,m,g=0,c=0):return ci([x-c for x in V[t,a,g,m].values()])
def say(n,txt,c,good):
    print(f'{n} {txt}: {c[0]:+.2f} [{c[1]:+.2f}, {c[2]:+.2f}]',good)
def up(c,z=0):return '지지' if c[1]>z else '기각' if c[2]<z else '미결'
def dn(c,z=0):return '지지' if c[2]<z else '기각' if c[1]>z else '미결'
for t in ('long','short','shared'):
    print(t)
    for r,g in sorted({(k[1],k[2]) for k in V if k[0]==t},key=lambda q:['order','link','cell','mixed','middle','fast','slow','pass-same','pass-varied','pass-order','direct'].index(q[0])*9+q[1]):
        print(f'  {r:12s} {g} '+' '.join(f"{m} {ci(list(V[t,r,g,m].values()))[0]:.2f}" for m in 'steps full near corr speed'.split()))
for t in ('long','short'):
    print('판정',t)
    for n,o in ((1,'order'),(2,'cell'),(3,'mixed')):c=d(t,'link',o,'near');say(n,f'시간 link-{o}',c,up(c))
    c=d(t,'link','order','steps');say(4,'순서 link-order (>-5)',c,up(c,-5))
    for r in ('fast','slow'):
        c=d(t,r,'link','steps');say(5,f'순서 {r}-link (>-5)',c,up(c,-5));c=one(t,r,'corr',c=.7);say(5,f'상관 {r}-0.7',c,up(c))
    c=d(t,'pass-varied','pass-same','steps',1,1);say(6,'순서 바꿔가며-똑같이',c,up(c))
    c=d(t,'pass-varied','pass-order','near',1,1);say(7,'시간 넘김: 시간째-순서만',c,up(c))
    c=d(t,'pass-varied','direct','steps',1,1);say(8,'순서 넘김-직접 겪음',c,dn(c))
    c=d(t,'middle','link','steps');say(9,'순서 가운데서-처음부터',c,dn(c))
    c=d(t,'pass-varied','link','near',1,0);say('보조','시간 넘김-원래',c,'')
    c=d(t,'pass-varied','pass-varied','steps',2,1);say('보조','순서 두 번째-첫 번째 넘김',c,'')
c=d('shared','link','cell','near');say(10,'겹치는 자극 시간 link-cell',c,up(c))
