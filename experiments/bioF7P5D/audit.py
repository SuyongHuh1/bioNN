"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
S={};M={};Q={};X={};n=0
for r in list(csv.reader(open('cases.csv')))[1:]:
    n+=1;s,c=int(r[1]),int(r[2])
    if r[0]=='S': S[s,c,int(r[3])]=[float(x) for x in r[4:8]]
    if r[0]=='M': M[s,c]=[float(x) for x in r[3:7]]
    if r[0]=='Q': Q[s,c]=[float(x) for x in r[3:5]]
    if r[0]=='R': X[s,c]=[float(x) for x in r[3:5]]
U=range(109000,109128);assert n==128*4*11 and len(S)==128*16 and {k[0] for k in S}==set(U) and len(M)==len(Q)==len(X)==512
for d in (S,M,Q,X):
    for v in d.values(): assert all(x in (0,.25,.5,.75,1) for x in v)
T=open('summary.txt').read();k=0
def iv(x,c): x=[c*a for a in x];m=mean(x);e=3.5*stdev(x)/sqrt(len(x));return '%+.2f [%.2f, %.2f]'%(m,m-e,m+e)
N={0:'0 매 틱',2:'2 아무 틱',3:'3 천천히 매 틱'}
P=[('경험 2: 바뀔 때 - 매 틱',[S[s,1,1][1]-S[s,0,1][1] for s in U],100),('담긴 양: 경험 4 뒤 - 경험 2 뒤',[sum(S[s,1,3])-sum(S[s,1,1]) for s in U],1),('경험 4 뒤 경험 1 - 50%',[S[s,1,3][0]-.5 for s in U],100),('섞어 배운 양 - 3',[sum(M[s,1])-3 for s in U],1),('섞어 - 차례',[sum(M[s,1])-sum(S[s,1,3]) for s in U],1),('경험 1: 섞어 - 차례',[Q[s,1][0]-X[s,1][0] for s in U],100)]
for c in N: P+=[('경험 2 뒤 경험 1: 바뀔 때 - '+N[c],[S[s,1,1][0]-S[s,c,1][0] for s in U],100),('바뀔 때 - '+N[c],[sum(S[s,1,3])-sum(S[s,c,3]) for s in U],1)]
for t,x,c in P: w=t+' '+iv(x,c);assert w in T,w;k+=1
print(n,'행 불변 조건 통과, 사전 판정 구간',k,'개 일치')
