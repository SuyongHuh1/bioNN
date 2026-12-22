"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
C=list(csv.DictReader(open('cases.csv')));A={};B={}
for r in C:
    v={q:float(r[q]) for q in ('both','switched','correct','repeated')};a=int(r['method'])
    assert 0<=v['both']<=v['correct']<=v['switched']<=1 and v['switched']+v['repeated']<=1+1e-6
    if a!=2: assert v['both'] in (0,1) and (v['both']==1)==(v['correct']==1)
    k=(int(r['seed']),int(r['always7']),a,int(r['epoch']),int(r['test_L']));d=A if r['part']=='1' else B;assert k not in d;d[k]=v
S=range(105000,105128);S2=range(106000,106256)
assert len(A)==128*12*2*12 and {k[0] for k in A}==set(S) and len(B)==256*4*4 and {k[0] for k in B}==set(S2)
T=open('summary.txt').read()
def iv(x): x=[100*a for a in x];m=mean(x);e=3.5*stdev(x)/sqrt(len(x));return '%+.2f [%.2f, %.2f]'%(m,m-e,m+e)
def h(s,a,Ls=(5,8,11),fix=0): return mean(A[s,fix,a,2048,L]['both'] for L in Ls)
n=0
for a,b,t in ((4,0,'감각 피로 - 없음'),(4,6,'감각 피로 - 엉뚱한 피로'),(1,0,'끝 신호 - 없음'),(1,2,'끝 신호 - 아무 때'),(5,4,'신호+피로 - 감각 피로'),(5,1,'신호+피로 - 끝 신호')):
    w=iv([h(s,a)-h(s,b) for s in S]);assert t+' '+w in T,(t,w);n+=1
F=(3,4,11,12);w=iv([h(s,5,F)-h(s,5,F,1) for s in S]);assert '신호+피로 3·4·11·12틱: 다름 - 7틱 '+w in T,w;n+=1
g=lambda s,a,q:B[s,0,a,512,12][q]
for a,t in ((0,'0 없음'),(1,'1 끝 신호'),(4,'4 감각 피로')): w=iv([2*g(s,a,'correct')-g(s,a,'switched') for s in S2]);assert '가설1 갈래 '+t+' '+w in T,(t,w);n+=1
for a,b,t in ((1,0,'가설2 끝 신호 - 없음'),(4,0,'가설3 감각 피로 - 없음'),(4,6,'가설3 감각 피로 - 엉뚱한 피로')): w=iv([g(s,a,'both')-g(s,b,'both') for s in S2]);assert t+' '+w in T,(t,w);n+=1
print('1부',len(A),'행, 2부',len(B),'행 불변 조건 통과, 구간',n,'개 일치')
