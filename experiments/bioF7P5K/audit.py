"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
csv.field_size_limit(10**7);O={}
for r in csv.DictReader(open('cases.csv')): O[r['config'],int(r['seed'])]={k:[float(x) for x in r[k].split()] for k in r if k not in('config','seed')}
U=range(116000,116128);C={k[0] for k in O};assert len(C)==18 and len(O)==18*128
for (c,u),d in O.items():
    n=128 if c.startswith('full') else 64;assert all(len(d[k])==n for k in ('times','just_after','one_step','two_step')) and all(2<=t<=256 for t in d['times']) and all(x in(0,.25,.5,.75,1) for x in d['one_step']+d['just_after'])
    assert sum(d['speed_hist'])==sum(d['slow_and_speed_counts'][8:]);assert c.endswith('equal') or c.startswith('full') or d['times']==O['fix-0',u]['times']
def keep(c,lo,hi):
    o=[]
    for u in U:
        d=O[c,u];x=[a for a,t in zip(d['one_step'][:-8],d['times'][:-8]) if lo<=t<hi];o.append(100*mean(x) if x else None)
    return o
g=lambda k,f:lambda c:[f(O[c,u][k]) for u in U]
tot,two,new,first=g('one_step',sum),g('two_step',sum),g('just_after',lambda x:100*mean(x[-16:])),g('just_after',lambda x:100*mean(x[:16]))
mid=g('slow_and_speed_counts',lambda b:100*b[9]/sum(b[8:]));sl=g('slow_and_speed_counts',lambda b:100*b[1]/max(1,sum(b[:8])))
D=lambda a,b:[None if x is None or y is None else x-y for x,y in zip(a,b)]
fr=lambda c:keep(c,80,257);br=lambda c:keep(c,2,12);c,a='cell-.3','alone-.5'
Q=[('1a 자주: 함께-고정 .0001',D(fr(c),fr('fix-.0001')),'%p'),('1b 직후: 함께-고정 .0001',D(new(c),new('fix-.0001')),'%p'),('2a 담긴 수: 함께-혼자',D(tot(c),tot(a)),''),('2b 두 걸음: 함께-혼자',D(two(c),two(a)),''),('3 자주: 제 세포-엉뚱한 세포',D(fr(c),fr('wrongcell-.3')),'%p'),('4a 함께 스친',br(c),'%'),('4a 함께 자주',fr(c),'%'),('4b 혼자 스친',br(a),'%'),('4b 혼자 자주',fr(a),'%'),('5a 중간 빠르기',mid(c),'%'),('5b 중간: 흩은 횟수-같은 횟수',D(mid(c),mid('cell-equal')),'%p'),('6a 자주: 함께-붙들지 않음',D(fr(c),fr('cell-nohold')),'%p'),('6b 자주: 혼자-붙들지 않음',D(fr(a),fr('alone-nohold')),'%p'),('7 느린 연결 중 스친 것만',sl(c),'%'),('8 직후: 뒤 16-앞 16',D(new('full-cell'),first('full-cell')),'%p'),('9 연결 96개: 함께-풀리지 않음',D(tot('few-cell'),tot('few-fix-0')),'')]
T=open('summary.txt').read()
for t,x,z in Q:
    x=[v for v in x if v is not None];m=mean(x);e=3.5*stdev(x)/sqrt(len(x));s='   %s %+.2f [%.2f, %.2f]%s (n%d)'%(t,m,m-e,m+e,z,len(x));assert s in T,s
print(len(O),'행 불변 조건 통과, 사전 판정 구간',len(Q),'개 일치')
