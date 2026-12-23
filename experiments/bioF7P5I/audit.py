"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
S={};R={}
for r in list(csv.reader(open('cases.csv')))[1:]:
    if r[1]=='S': S[r[0],int(r[2]),int(r[4])]=float(r[5])
    else: R[r[0],int(r[2])]=[float(x) for x in r[4:16]]
U=range(114000,114128);C=sorted({k[0] for k in R});assert len(C)==14 and len(R)==128*14 and len(S)==2*len(R)
assert all(v in (0,.25,.5,.75,1) for v in S.values())
for u in U:
    for c in C: assert S[c,u,0]==S['race' if c.startswith('race') else 'value',u,0]      # 옮기기 전 장기 회로는 규칙이 같으면 같다
    for c in ('diag-short','diag-long','diag-order','diag-order-short','real','value-4x'): assert R[c,u]==R['value',u]
T=open('summary.txt').read();n=0
def iv(x): x=[100*a for a in x];m=mean(x);e=3.5*stdev(x)/sqrt(len(x));return '%+.2f [%.2f, %.2f]%%p'%(m,m-e,m+e)
d=lambda p,q:[S[p,u,1]-S[q,u,1] for u in U]
for t,p,q in (('1a 시간 문턱-값 문턱','time','value'),('1b 값x시간-값 문턱','valuetime','value'),('2 경주-값 문턱, 실제 경험','race-real','real'),('3 경주-값 문턱, 되켜짐','race','value'),('4a 버팀-값 문턱','hold','value'),('4b 버팀-순서 섞음','hold','hold-shuffle'),('5 네 배 되켜짐: 버팀-값 문턱','hold-4x','value-4x'),('6a 진단: 짧은 것만 늘림-그대로','diag-short','value'),('6b 진단: 긴 것만 자름-그대로','diag-long','value')): assert '   '+t+' '+iv(d(p,q)) in T,(t,iv(d(p,q)));n+=1
print(len(R)+len(S),'행 불변 조건 통과, 사전 판정 구간',n,'개 일치')
