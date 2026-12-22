"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
F={};S={}
for r in list(csv.reader(open('cases.csv')))[1:]:
    if r[1]=='F': F[r[0],int(r[2]),int(r[3]),int(r[4])]=[float(x) for x in r[5:11]]
    else: S[r[0],int(r[2]),int(r[3])]=[float(x) for x in r[4:8]]
U=range(111000,111128);assert len(F)==128*7*14 and len(S)==128*7*5
for v in F.values(): assert v[0] in (0,.5,1) and v[1] in (0,.5,1) and v[1]<=v[0] and (v[3]>0)==(v[0]>0)
for u in U:
    for s in range(5): assert S['1000',u,s]==S['1300',u,s]      # 바깥 붙듦은 배움을 바꾸지 않는다
T=open('summary.txt').read();n=0
def iv(x): x=[100*a for a in x];m=mean(x);e=3.5*stdev(x)/sqrt(len(x));return '%+.2f [%.2f, %.2f]%%'%(m,m-e,m+e)
q=lambda c,s=0,m=0:[F[c,u,s,m][1] for u in U];d=lambda a,b:[x-y for x,y in zip(q(a),q(b))]
for t,x in (('1 스스로 이어 감: 1011-1000',d('1011','1000')),('2 길이 변화: 1001-1000',d('1001','1000')),('3 버팀: 1011-1001',d('1011','1001')),('4 바깥 붙듦과: 1011-1300',d('1011','1300')),('5 경험 2 뒤 경험 1 다다음: 1011',q('1011',1,0)),('6 섞어-차례 합: 1011',[sum(F['1011',u,4,m][1]-F['1011',u,3,m][1] for m in range(4)) for u in U])): assert '   '+t+' '+iv(x) in T,(t,iv(x));n+=1
print(len(F)+len(S),'행 불변 조건 통과, 사전 판정 구간',n,'개 일치')
