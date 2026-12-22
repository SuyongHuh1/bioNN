"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
K={}
for r in csv.DictReader(open('cases.csv')):
    v={q:float(r[q]) for q in ('both','switched','correct','repeated')};k=tuple(int(r[q]) for q in ('seed','fatigue','gate','epoch','test_L'));assert k not in K;K[k]=v
    assert v['both'] in (0,1) and (v['both']==1)==(v['correct']==1) and v['correct']<=v['switched'] and v['switched']+v['repeated']<=1+1e-6
S=range(107000,107128);assert len(K)==128*2*5*2*12 and {k[0] for k in K}==set(S);T=open('summary.txt').read();n=0
def iv(x): x=[100*a for a in x];m=mean(x);e=3.5*stdev(x)/sqrt(len(x));return '%+.2f [%.2f, %.2f]'%(m,m-e,m+e)
def h(s,g,Ls,q='both',F=0): return mean(K[s,F,g,2048,L][q] for L in Ls)
A,B,C=(3,4,5,6),(5,8,11),(9,10,11,12)
sec=lambda a,b:T.split(a)[1].split(b)[0]
for t,part,g,b,Ls in (('둘레 - 매 틱',sec('판정 1','판정 2'),2,0,A),('둘레 - 아무 때',sec('판정 1','판정 2'),2,4,A),('둘레 - 매 틱',sec('판정 2','판정 3'),2,0,B),('둘레 - 아무 때',sec('판정 2','판정 3'),2,4,B),('내가 - 매 틱',sec('판정 4','보조'),1,0,A),('내가 - 아무 때',sec('판정 4','보조'),1,3,A)):
    w=iv([h(s,g,Ls)-h(s,b,Ls) for s in S]);assert t+' '+w in part,(t,w);n+=1
w=iv([h(s,2,A,'switched')-h(s,2,C,'switched') for s in S]);assert w in sec('판정 3','판정 4'),w;n+=1
print(len(K),'행 불변 조건 통과, 사전 판정 구간',n,'개 일치')
