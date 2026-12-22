"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
S={};G={};n=0
for r in list(csv.reader(open('cases.csv')))[1:]:
    n+=1
    if r[1]=='S': S[r[0],int(r[2]),int(r[3])]=[float(x) for x in r[4:9]]
    if r[1]=='G': G[r[0],int(r[2]),int(r[3])]=[float(x) for x in r[4:7]]
U=range(112000,112128);C=sorted({k[0] for k in S});assert len(C)==14 and len(S)==128*(14*4+1) and len(G)==128*13*3
for v in S.values(): assert all(x in (0,.25,.5,.75,1) for x in v[:4])
for v in G.values(): assert 0<=v[0]<=v[2]+1e-9<=1      # 굳은 정도는 바뀐 연결의 비율을 넘지 못한다
for u in U:
    for t in ('128','512','2048'): assert S['13-%s-0-0'%t,u,0]==S['13-%s-2048-0'%t,u,0]      # 첫 경험은 빈 시간보다 앞선다
    assert S['13-512-2048-0',u,1-1]==S['13-512-2048-1',u,0]
T=open('summary.txt').read();k=0
def iv(x,s=100): x=[s*a for a in x];m=mean(x);e=3.5*stdev(x)/sqrt(len(x));return '%+.2f [%.2f, %.2f]'%(m,m-e,m+e)
old=lambda c:[sum(S[c,u,3][:3])/3 for u in U];new=lambda c:[(S[c,u,1][1]+S[c,u,2][2]+S[c,u,3][3])/3 for u in U];tot=lambda c:[sum(S[c,u,3][:4]) for u in U];d=lambda a,b:[x-y for x,y in zip(a,b)]
B,X,X0='0-512-0-0','13-512-2048-0','13-512-0-0'
for t,x,s in (('1 옛 기억: 빈 시간 있음-없음',d(old(X),old(X0)),100),('2a 옛 기억: 주 규칙-굳지 않음',d(old(X),old(B)),100),('2b 새 학습: 주 규칙-굳지 않음',d(new(X),new(B)),100),('3 옛 기억: 주 규칙-위치 섞음',d(old(X),old('13-512-2048-1')),100),('4a 옛 기억, 빈 시간 없음: 쓰임-주 규칙',d(old('9-512-0-0'),old(X0)),100),('4b 옛 기억, 빈 시간 있음: 쓰임-주 규칙',d(old('9-512-2048-0'),old(X)),100),('5 담긴 양: 주 규칙-거의 즉시',d(tot(X),tot('1-64-0-0')),1)): assert '   '+t+' '+iv(x,s) in T,(t,iv(x,s));k+=1
print(n,'행 불변 조건 통과, 사전 판정 구간',k,'개 일치')
