import csv,sys,math
from collections import defaultdict
V=defaultdict(dict);M='steps full ends near extra exact'.split()
for r in csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'recall.csv')):
    for m in M:
        if r[m]!='':V[r['length'],r['reading'],r['rule'],int(r['gen']),m][r['seed']]=float(r[m])
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-3.5*s,a+3.5*s
def d(L,a,ga,b,gb,m,ra='pass',rb='pass',mb=None):
    A,B=V[L,a,ra,ga,m],V[L,b,rb,gb,mb or m];return ci([A[k]-B[k] for k in A])
def say(n,txt,c,v=''):print(f'{n} {txt}: {c[0]:+.2f} [{c[1]:+.2f}, {c[2]:+.2f}] {v}')
def up(c,z=0):return '지지' if c[1]>z else '기각' if c[2]<z else '미결'
def dn(c,z=0):return '지지' if c[2]<z else '기각' if c[1]>z else '미결'
for L in ('16','12'):
    print('길이',L)
    for a in ('full','share','share-same','fixed'):
        for r,g in (('pass',0),('stop-alone',0),('pass',1),('pass',2),('pass',3)):
            print(f'  {a:10s} {r:10s} {g} '+' '.join(f"{m} {ci(list(V[L,a,r,g,m].values()))[0]:.1f}" for m in M if V[L,a,r,g,m]))
    c=d(L,'full',0,'share',0,'extra');say(1,'덤이 붙은 장면 full-share',c,up(c))
    c=d(L,'share',0,'full',0,'steps');say(2,'혼자 떠올린 순서 share-full (>-5)',c,up(c,-5))
    for g,n in ((1,3),(3,4)):c=d(L,'share',g,'full',g,'steps');say(n,f'{g}번 넘긴 순서 share-full',c,up(c))
    c=d(L,'share',3,'full',3,'near');say(5,'3번 넘긴 시간 share-full (>-5)',c,up(c,-5))
    c=d(L,'share',0,'share',0,'ends','pass','stop-alone');say(6,'스스로 멈춤 견줌-홀로',c,up(c))
    c=d(L,'share',0,'share',0,'full',mb='ends');say(6,'다 맞고도 못 멈춘 몫 (<10)',c,dn(c,10))
    c=d(L,'share',1,'share-same',1,'steps');say(7,'1번 넘긴 순서 바꿔가며-똑같이',c,up(c))
    c=d(L,'share',1,'share',0,'steps');say(8,'순서 1번 넘김-원래',c,dn(c))
    c=d(L,'share',3,'fixed',3,'steps');say('보조','3번 넘긴 순서 share-fixed',c)
    c=d(L,'share',3,'share',1,'steps');say('보조','순서 3번-1번',c)
