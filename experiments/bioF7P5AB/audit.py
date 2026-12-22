"""analysis.py와 코드를 나누지 않는 검산. NumPy를 쓰지 않고 cases.csv에서 다시 센다."""
import csv,re
from math import sqrt
from statistics import mean,stdev
C=list(csv.DictReader(open('cases.csv')));K={}
for r in C:
    k=(int(r['seed']),int(r['method']),int(r['train_L']),int(r['test_L']));assert k not in K;K[k]={q:float(r[q]) for q in ('both','switched','correct','repeated','writes')}
S=range(99800,99864);assert len(K)==64*7*4*4 and {k[0] for k in K}==set(S)
for k,v in K.items():
    assert 0<=v['both']<=v['correct']<=v['switched']<=1 and v['switched']+v['repeated']<=1+1e-6
    if k[1]!=2: assert v['both'] in (0,1) and (v['both']==1)==(v['correct']==1)
    assert v['writes']==K[k[0],k[1],k[2],3]['writes']
T=open('summary.txt').read()
def iv(x): x=[100*a for a in x];m=mean(x);e=3.5*stdev(x)/sqrt(64);return '%+.2f [%.2f, %.2f]'%(m,m-e,m+e)
def col(a,L,q): return [K[s,a,L,L][q] for s in S]
n=0
for L in (6,12,24):
    b=T.split('===== %d틱'%L)[1].split('=====')[0].split('배운 길이')[0]
    for a,c,t in ((1,0,'끝 신호 - 없음: 둘 다'),(1,2,'끝 신호 - 아무 때: 둘 다'),(4,0,'감각 피로 - 없음: 둘 다'),(4,6,'감각 피로 - 엉뚱한 피로: 둘 다')):
        want=iv([x-y for x,y in zip(col(a,L,'both'),col(c,L,'both'))]);assert t+' '+want in b,(L,t,want);n+=1
    for a,t in ((0,'0 없음'),(1,'1 끝 신호'),(4,'4 감각 피로')):
        want=iv([2*x-y for x,y in zip(col(a,L,'correct'),col(a,L,'switched'))]);assert t+' '+want in b,(L,t,want);n+=1
print('경로 1792, 검사 행',len(K),'불변 조건 통과, 구간',n,'개 일치')
