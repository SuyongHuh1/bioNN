"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
O={(r['config'],int(r['seed'])):{k:[float(x) for x in r[k].split()] for k in r if k not in('config','seed')} for r in csv.DictReader(open('cases.csv'))}
U=range(120000,120128);assert len(O)==12*128
for (c,u),d in O.items(): assert all(len(d[k])==32 for k in ('times','sense_cue0','sense_cue1','sense_cue2')) and all(x in(0,.25,.5,.75,1) for x in d['sense_cue1']) and d['times']==O['base',u]['times'] and all(0<=x<=1.001 for x in d['similarity'])
t=lambda c:[sum(O[c,u]['sense_cue1']) for u in U];s=lambda c:[O[c,u]['similarity'][2] for u in U];y=lambda c:[100*O[c,u]['similarity'][8] for u in U];D=lambda f,a,b:[p-q for p,q in zip(f(a),f(b))]
Q=[('1a 감쇠-고른 약함',D(t,'rest-decay','rest-weak'),''),('1b 감쇠-거꾸로',D(t,'rest-decay','rest-rise'),''),('2a 3틱째 닮음: 감쇠-기준 힘',D(s,'rest-decay','rest'),''),('2b 알아봄: 감쇠-기준 힘',D(y,'rest-decay','rest'),'%p'),('3a 둘 다 줄임-기준',D(t,'rest-weak','base'),''),('3b 둘 다 줄임-피로만',D(t,'rest-weak','rest'),''),('3c 둘 다 줄임-힘만',D(t,'rest-weak','weak'),''),('4a 넓게-기준',D(t,'wide','base'),''),('4b 알아봄: 넓게-기준',D(y,'wide','base'),'%p'),('5a 넓게 같은 자리-기준',D(t,'wide-even','base'),''),('5b 알아봄: 넓게 같은 자리-기준',D(y,'wide-even','base'),'%p'),('6a 함께-넓게만',D(t,'wide-restdecay','wide'),''),('6b 함께-시간만',D(t,'wide-restdecay','rest-decay'),'')]
T=open('summary.txt').read()
for a,x,z in Q: m=mean(x);e=3.5*stdev(x)/sqrt(len(x));q='   %s %+.3f [%.3f, %.3f]%s (n%d)'%(a,m,m-e,m+e,z,len(x));assert q in T,q
print(len(O),'행 불변 조건 통과, 사전 판정 구간',len(Q),'개 일치')
