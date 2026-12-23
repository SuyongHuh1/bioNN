"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
S={};R={}
for r in list(csv.reader(open('cases.csv')))[1:]:
    if r[1]=='S': S[r[0],int(r[2]),int(r[3]),int(r[4])]=[float(x) for x in r[5:9]]
    else: R[r[0],int(r[2]),int(r[3])]=[float(x) for x in r[4:13]]
U=range(113000,113128);assert len(R)==128*(7*4+7) and len(S)==2*len(R)
for v in R.values(): assert 0<=v[2]<=v[3] and v[0]+v[1]+v[8]<=1.0011 and v[6]<=4 and v[5]<=6
for v in S.values(): assert all(x in (0,.25,.5,.75,1) for x in v)
for u in U:
    for c in ('t-shuffle','t-real','t-correct','t-timed','t-both','t-half'): assert S[c,u,0,0]==S['t-replay',u,0,0] and R[c,u,0]==R['t-replay',u,0]==R['g',u,0]   # 옮기기 전까지는 같은 회로
    assert S['g',u,0,0]==S['g',u,0,1]
T=open('summary.txt').read();n=0
def iv(x): x=[100*a for a in x];m=mean(x);e=3.5*stdev(x)/sqrt(len(x));return '%+.2f [%.2f, %.2f]%%'%(m,m-e,m+e)
acc=lambda c:[R[c,u,0][2]/max(1,R[c,u,0][3]) for u in U];a=lambda c,j=1:[S[c,u,0,j][0] for u in U];d=lambda p,q:[x-y for x,y in zip(p,q)]
for t,x in (('1a 최근 자극이 나온 틱의 비율',[R['g',u,0][0] for u in U]),('1b 이어짐의 정확도',acc('g')),('2 정확도: 연결 있음-없음',d(acc('g'),acc('g-nolink'))),('3 경험 4 뒤 최근-옛',[R['g',u,3][0]-R['g',u,3][1] for u in U]),('4a 되켜짐 뒤-앞',d(a('t-replay'),a('t-replay',0))),('4b 되켜짐-순서 섞음',d(a('t-replay'),a('t-shuffle'))),('5 되켜짐-실제',d(a('t-replay'),a('t-real'))),('6 맞는 이어짐: 3틱 맞춤-그대로',d(a('t-both'),a('t-correct')))): assert '   '+t+' '+iv(x) in T,(t,iv(x));n+=1
print(len(R)+len(S),'행 불변 조건 통과, 사전 판정 구간',n,'개 일치')
