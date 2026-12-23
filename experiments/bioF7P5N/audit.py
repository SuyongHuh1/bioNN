"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
O={(r['config'],int(r['seed'])):{k:[float(x) for x in r[k].split()] for k in r if k not in('config','seed')} for r in csv.DictReader(open('cases.csv'))}
U=range(119000,119128);assert len(O)==6*128
for (c,u),d in O.items(): assert all(len(d[k])==32 for k in ('times','sense_cue0','sense_cue1','sense_cue2','group_cue0')) and all(x in(0,.25,.5,.75,1) for x in d['sense_cue0']+d['sense_cue1']) and d['times']==O['bx0-learn0',u]['times']
s=lambda v,k,b='.03':[sum(O['bx%s-learn%d'%(b,v),u]['sense_cue%d'%k]) for u in U];c=lambda v,i:[O['bx.03-learn%d'%v,u]['connections'][i] for u in U];D=lambda a,b:[x-y for x,y in zip(a,b)]
Q=[('1 단서만 1개',D(s(0,1),s(0,0)),''),('2 배움만 1개',D(s(1,0),s(0,0)),''),('3a 배움만-단서만 1개',D(s(1,0),s(0,1)),''),('3b 배움만-단서만 2개',D(s(2,0),s(0,2)),''),('4 단서 1개: 달라지며 배움-똑같이 배움',D(s(1,1),s(0,1)),''),('5 양보 있음-없음',D(s(1,0),s(1,0,'0')),''),('6a 연결: 1개 바뀜-2x안 바뀜',[x-2*y for x,y in zip(c(1,0),c(0,0))],''),('6b 고친 횟수 차이',[100*(x/y-1) for x,y in zip(c(1,2),c(0,2))],'%')]
T=open('summary.txt').read()
for t,x,z in Q: m=mean(x);e=3.5*stdev(x)/sqrt(len(x));q='   %s %+.3f [%.3f, %.3f]%s (n%d)'%(t,m,m-e,m+e,z,len(x));assert q in T,q
print(len(O),'행 불변 조건 통과, 사전 판정 구간',len(Q),'개 일치')
