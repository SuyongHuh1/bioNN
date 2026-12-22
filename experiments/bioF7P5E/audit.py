"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
H={};S={}
for r in list(csv.reader(open('cases.csv')))[1:]:
    if r[1]=='H': H[r[0],int(r[2]),int(r[3]),int(r[4])]=[float(x) for x in r[5:20]]
    else: S[r[0],int(r[2]),int(r[3])]=[float(x) for x in r[4:8]]
U=range(110000,110128);assert len(H)==128*4*4*5 and len(S)==128*16
for (c,u,s,k),v in H.items(): assert all(0<=x<=1 for x in v[:8]) and all(x>=0 for x in v[8:14]) and 0<=v[14]<=32
for u in U:
    for s in range(4):
        assert S['00',u,s]==S['03',u,s] and S['10',u,s]==S['13',u,s]      # 붙듦은 배움과 첫 걸음을 바꾸지 않는다
        for a,b in (('00','03'),('10','13')): assert H[a,u,s,0][:4]==H[b,u,s,0][:4]
T=open('summary.txt').read();n=0
def iv(x): m=mean(x);e=3.5*stdev(x)/sqrt(len(x));return '%+.3f [%.3f, %.3f]'%(m,m-e,m+e)
q=lambda c,s,k,i:[H[c,u,s,k][i] for u in U];d=lambda a,b:[100*(x-y) for x,y in zip(q(a,0,0,4),q(b,0,0,4))]
for t,x in (('바뀔 때',q('10',1,3,12)),('바뀔 때+붙듦',q('13',1,3,12)),('바뀔 때 - 매 틱',d('10','00')),('바뀔 때+붙듦 - 바뀔 때',d('13','10')),('바뀔 때+붙듦 - 매 틱',d('13','00'))): assert '   '+t+' '+iv(x) in T,(t,iv(x));n+=1
print(len(H)+len(S),'행 불변 조건 통과, 사전 판정 구간',n,'개 일치')
