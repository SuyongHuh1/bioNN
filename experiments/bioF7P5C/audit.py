"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
K={}
for r in csv.DictReader(open('cases.csv')):
    k=(int(r['seed']),int(r['method']),int(r['B']));assert k not in K;v={q:float(r[q]) for q in r if q not in('seed','method','B')};K[k]=v
    assert all(0<=v[q]<=1.0001 for q in ('sim_after','share_after','A_group_kept','A_after','B_after','A_initial')) and v['A_after']*4==int(v['A_after']*4)
S=range(108000,108128);assert len(K)==128*10*2 and {k[0] for k in K}==set(S)
for s in S:
    for g in (0,1,2): assert K[s,g,2]['A_group_kept']>.9999
T=open('summary.txt').read();n=0
def iv(x,c): x=[c*a for a in x];m=mean(x);e=3.5*stdev(x)/sqrt(len(x));return '%+.2f [%.2f, %.2f]'%(m,m-e,m+e)
C={4:6,5:6,8:9};N={4:'4 무리로 자람',5:'5 무리+억제',8:'8 무리로 옮기기'}
p1=T.split('판정 1')[1].split('판정 2')[0];p2=T.split('판정 2')[1].split('판정 3')[0];p3=T.split('판정 3')[1]
for g in C:
    a=p1.split(N[g])[1].split('- 대조')
    for m in (1,2):
        for b,t in ((1,'고정'),(C[g],'대조')): w='B%d - %s '%(m,t)+iv([K[s,g,m]['sim_after']-K[s,b,m]['sim_after'] for s in S],1);assert w in p1.split(N[g])[1],w;n+=1
    for b,t in ((1,'고정'),(C[g],'대조')): w='A - %s '%t+iv([K[s,g,2]['A_after']-K[s,b,2]['A_after'] for s in S],100);assert w in p2.split(N[g])[1],w;n+=1
for b,q,t in ((0,'A_after','B2 뒤 A: 바뀔 때 - 매 틱'),(2,'A_after','B2 뒤 A: 바뀔 때 - 아무 틱'),(0,'B_after','B2: 바뀔 때 - 매 틱')): w=t+' '+iv([K[s,1,2][q]-K[s,b,2][q] for s in S],100);assert w in p3,w;n+=1
print(len(K),'행 불변 조건 통과, 사전 판정 구간',n,'개 일치')
