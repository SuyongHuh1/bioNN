"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
O={(r['config'],int(r['seed'])):{k:[float(x) for x in r[k].split()] for k in r if k not in('config','seed')} for r in csv.DictReader(open('cases.csv'))}
U=range(121000,121128);assert len(O)==9*128
for (c,u),d in O.items():
    assert all(len(d[k])==32 for k in ('times','sense_cue0','sense_cue1','sense_cue2')) and all(x in(0,.25,.5,.75,1) for x in d['sense_cue1']+d['sense_cue2']) and d['times']==O['s',u]['times']
    if c in ('s','b','b-v2'): assert d['connections'][3]==(512 if c=='s' else 2048)*8
t=lambda c,k=1:[sum(O[c,u]['sense_cue%d'%k]) for u in U];s=lambda c,i,f=1:[f*O[c,u]['similarity'][i] for u in U];w=lambda c,I:[sum(O[c,u]['connections'][i] for i in I) for u in U];D=lambda a,b:[p-q for p,q in zip(a,b)];q='b-in.1'
Q=[('1a 첫 틱 닮음',D(s(q,0),s('b',0)),''),('1b 알아봄',D(s(q,8,100),s('b',8,100)),'%p'),('2a 담긴 수, 단서 1개',D(t(q),t('b')),''),('2b 담긴 수, 단서 2개',D(t(q,2),t('b',2)),''),('3 배움-무작위 세기',D(t(q),t('b-rand')),''),('4a 작은 회로 담긴 수',D(t('s-in.1'),t('s')),''),('4b 작은 회로 알아봄',D(s('s-in.1',8,100),s('s',8,100)),'%p'),('5 큰 회로 이득-작은 회로 이득',D(D(t(q),t('b')),D(t('s-in.01'),t('s'))),''),('6 단서 2개: 달라지며-똑같이 배움',D(t(q,2),t('b-in.1-same',2)),''),('7 배움 2개 바뀜',D(t('b-v2-in.1'),t('b-v2')),''),('8a 세포끼리 연결',D(w(q,(0,)),w('b',(0,))),''),('8b 모든 연결',D(w(q,(0,1,3)),w('b',(0,1,3))),'')]
T=open('summary.txt').read()
for a,x,z in Q: m=mean(x);e=3.5*stdev(x)/sqrt(len(x));v='   %s %+.3f [%.3f, %.3f]%s (n%d)'%(a,m,m-e,m+e,z,len(x));assert v in T,v
print(len(O),'행 불변 조건 통과, 사전 판정 구간',len(Q),'개 일치')
