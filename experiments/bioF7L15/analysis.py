import csv,sys,math
from collections import defaultdict
V=defaultdict(dict)
for r in csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'recall.csv')):
    for k,v in r.items():
        if k not in('task','arm','seed') and v!='':V[r['task'],r['arm'],k][r['seed']]=float(v)
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-4*s,a+4*s
def d(t,a,b,m='own',mb=None):
    A,B=V[t,a,m],V[t,b,mb or m];return ci([A[k]-B[k] for k in A])
def up(c,z=0):return '지지' if c[1]>z else '기각' if c[2]<z else '미결'
def dn(c,z=0):return '지지' if c[2]<z else '기각' if c[1]>z else '미결'
def say(n,t,c,v):print(f'{n} {t}: {c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}] {v}')
T=list(dict.fromkeys(k[0] for k in V));A=list(dict.fromkeys(k[1] for k in V));M='steps near own partner own_cleared partner_cleared split one stable links'.split()
for t in T:
    print(t)
    for a in A:print(f'  {a:15s}'+' '.join(f"{m} {ci(list(V[t,a,m].values()))[0]:.2f}" if m=='stable' else f"{m} {ci(list(V[t,a,m].values()))[0]:.1f}" for m in M if V[t,a,m]))
print('판정 (%p, 시드 짝차 평균 ±4 표준오차)')
for t in('same2','same4','same7'):c=d(t,'long','L12');say(1,f'{t} 제 길: long-L12',c,up(c))
for t in('8','same7','24'):c=d(t,'long','L12','steps');say(2,f'{t} 순서: long-L12 (>-8)',c,up(c,-8))
c=d('same4','long','short');say(3,'same4 제 길: long-short',c,up(c))
c=d('same4','long','wrong');say(4,'same4 제 길: long-wrong',c,up(c))
c=d('same4','long','L12','own_cleared','own');say(5,'same4 제 길: 남은 활동을 지운 long-L12 (<+10)',c,dn(c,10))
c=d('8','strong','long','steps');say(6,'8 순서: strong-long',c,dn(c))
c=d('same4','strong','long');say(6,'same4 제 길: strong-long',c,up(c))
for n,a in((7,'long-noinner'),(8,'long-noprotect'),(9,'long-nohard')):
    c=d('same4',a,'long');say(n,f'same4 제 길: {a}-long (>-10)',c,up(c,-10));c=d('24',a,'long','steps');say(n,f'24 순서: {a}-long (>-8)',c,up(c,-8))
