"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
csv.field_size_limit(10**7);O={}
for r in csv.DictReader(open('cases.csv')): O[r['config'],int(r['seed'])]={k:[float(x) for x in r[k].split()] for k in r if k not in('config','seed')}
U=range(117000,117128);assert len(O)==10*128
for (c,u),d in O.items():
    assert all(len(d[k])==128 for k in ('times','just_after','one_step','two_step')) and all(2<=t<=256 for t in d['times']) and all(x in(0,.25,.5,.75,1) for x in d['one_step']+d['just_after'])
    # 읽는 자리만 다르고 배운 회로는 같아야 한다
    b=c.replace('-sense','-group');assert d['times']==O[b,u]['times'] and d['slow_and_speed_counts']==O[b,u]['slow_and_speed_counts']
def av(k,c,a,b,lo,hi):
    o=[]
    for u in U: x=[p for p,t in zip(O[c,u][k][a:b],O[c,u]['times'][a:b]) if lo<=t<hi];o.append(100*mean(x) if x else None)
    return o
D=lambda a,b:[None if x is None or y is None else x-y for x,y in zip(a,b)];s=lambda k,c:[sum(O[c,u][k][8 if k[0]=='s' else 0:]) for u in U]
br=lambda c,a=96,b=128:av('just_after',c,a,b,2,12);fr=lambda c:av('one_step',c,0,120,80,257);t='one_step';w='two_step';n='slow_and_speed_counts';S,G='base-sense','base-group'
Q=[('1a 담긴 수: 무리-감각',D(s(t,G),s(t,S)),''),('1b 두 걸음: 무리-감각',D(s(w,G),s(w,S)),''),('2a 스친 직후: 무리-감각',D(br(G),br(S)),'%p'),('2b 스친 직후, 무리: 끝-처음',D(br(G),br(G,0,32)),'%p'),('3a 평생 몫 스친 직후',D(br('cellshare-group'),br(G)),'%p'),('3b 평생 몫 자주',D(fr('cellshare-group'),fr(G)),'%p'),('4a 순간 몫 남은 연결',D(s(n,'moment-group'),s(n,G)),''),('4b 순간 몫 담긴 수',D(s(t,'moment-group'),s(t,G)),''),('5a 양보 스친 직후',D(br('yield-group'),br(G)),'%p'),('5b 양보 두 걸음',D(s(w,'yield-group'),s(w,G)),''),('5c 양보 자주',D(fr('yield-group'),fr(G)),'%p'),('6a 양보 감각 스친 직후',D(br('yield-sense'),br(S)),'%p'),('6b 양보 감각 두 걸음',D(s(w,'yield-sense'),s(w,S)),'')]
T=open('summary.txt').read()
for a,x,z in Q:
    x=[v for v in x if v is not None];m=mean(x);e=3.5*stdev(x)/sqrt(len(x));q='   %s %+.2f [%.2f, %.2f]%s (n%d)'%(a,m,m-e,m+e,z,len(x));assert q in T,q
print(len(O),'행 불변 조건 통과, 사전 판정 구간',len(Q),'개 일치')
