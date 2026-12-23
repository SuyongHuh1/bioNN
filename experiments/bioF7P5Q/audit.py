"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 원자료에서 다시 읽어 판정 구간을 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv,os
from math import sqrt
from statistics import mean,stdev
U=range(122000,122128)
def rd(c,u):
    t=yy=n=0
    for l in open('raw/%s_%d.csv'%(c,u)):
        p=l.rstrip().split(',')
        if p[0]=='N': n=len(p)-2
        if p[0]==('S2' if c[:4]=='back' else 'S1'): q=[float(x[:x.index('/')]) for x in p[2:]];assert all(x in(0,.25,.5,.75,1) for x in q);t=sum(q)
        if p[0]==('G' if c[:4]=='back' else 'G1'): yy=100*float(p[2+(6 if c[:4]=='back' else 8)])
    assert n==(64 if '64' in c else 32);return t,yy
C='s-fixed s-own s-err s-own-cellerr back-count back-err s64-fixed s64-err b-own b-err b64-own b64-err'.split();O={(c,u):rd(c,u) for c in C for u in U}
for r in csv.DictReader(open('cases.csv')): o=O[r['config'],int(r['seed'])];assert abs(float(r['stored'].split()[0])-o[0])<1e-6 and abs(float(r['recognized'].split()[0])-o[1])<1e-3
D=lambda a,b,i:[O[a,u][i]-O[b,u][i] for u in U]
Q=[(t+(', 담긴 수' if i==0 else ', 알아봄'),D(a,b,i),'' if i==0 else '%p') for t,a,b in (('1 작은 회로: 어긋남-제 모양','s-err','s-own'),('2 작은 회로: 어긋남-안 배움','s-err','s-fixed'),('5 큰 회로 64경험: 어긋남-제 모양','b64-err','b64-own')) for i in (1,0)]
Q+=[('3 세포끼리 어긋남-없음, 알아봄',D('s-own-cellerr','s-own',1),'%p'),('4 뒤 무리: 어긋남-횟수, 알아봄',D('back-err','back-count',1),'%p'),('6 큰 회로 32경험: 어긋남-제 모양, 담긴 수',D('b-err','b-own',0),'')]
T=open('summary.txt').read()
for a,x,z in Q: m=mean(x);e=3.5*stdev(x)/sqrt(len(x));v='   %s %+.3f [%.3f, %.3f]%s (n%d)'%(a,m,m-e,m+e,z,len(x));assert v in T,v
print(len(O),'파일 불변 조건 통과, 사전 판정 구간',len(Q),'개 일치')
