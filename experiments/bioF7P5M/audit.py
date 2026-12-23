"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
csv.field_size_limit(10**7);O={(r['config'],int(r['seed'])):{k:[float(x) for x in r[k].split()] for k in r if k not in('config','seed')} for r in csv.DictReader(open('cases.csv'))}
U=range(118000,118128);assert len(O)==10*128
for (c,u),d in O.items():
    n=128 if c.startswith('many') else 32;assert len(d['times'])==len(d['A_sense_one'])==len(d['A_group_one'])==n and all(x in(0,.25,.5,.75,1) for x in d['A_sense_one']+d['B_sense_one']);assert len(d['B_sense_one'])==(n if 'two' in c else 0)
# B를 붙이거나 B끼리 이어도 A는 그대로여야 한다
assert all(O['v1-two',u]['connections'][:2]==O['v1-twolink',u]['connections'][:2] and O['v1-two',u]['A_sense_one']==O['v1-twolink',u]['A_sense_one'] for u in U)
s=lambda c,k:[sum(O[c,u][k]) for u in U];p=lambda c,k,i:[O[c,u][k][i] for u in U];D=lambda a,b,f=1:[f*(x-y) for x,y in zip(a,b)];a,b='A_sense_one','B_sense_one'
G=lambda c,i:D(p(c,'similarity',i),p(c,'similarity',i+1));w=lambda c,f=1:[f*x for x in p(c,'connections',0)]
Q=[('1a 담긴 수: B→감각-A→감각',D(s('many-two',b),s('many-two',a)),''),('1b 담긴 수: B→감각-세포 1024',D(s('many-two',b),s('many-one1024',a)),''),('2 담긴 수: 세포 1024-512',D(s('many-one1024',a),s('many-two',a)),''),('3a 모임 1개: B-A',D(G('v1-two',2),G('v1-two',0)),''),('3b 모임 2개: B-A',D(G('v2-two',2),G('v2-two',0)),''),('4 알아봄: B-A',D(p('v1-two','similarity',6),p('v1-two','similarity',5),100),'%p'),('5 담긴 수 1개: B→감각-A→감각',D(s('v1-two',b),s('v1-two',a)),''),('6 담긴 수 1개: B끼리 이음-A→감각',D(s('v1-twolink',b),s('v1-twolink',a)),''),('7a 담긴 수: 1개 바뀜-안 바뀜',D(s('v1-two',a),s('v0-one',a)),''),('7b 연결: 1개 바뀜-2x안 바뀜',D(w('v1-two'),w('v0-one',2)),''),('8a 연결: 힘 3-5',D(w('v1-gain3'),w('v1-two')),''),('8b 담긴 수: 힘 3-5',D(s('v1-gain3',a),s('v1-two',a)),'')]
T=open('summary.txt').read()
for t,x,z in Q: m=mean(x);e=3.5*stdev(x)/sqrt(len(x));q='   %s %+.3f [%.3f, %.3f]%s (n%d)'%(t,m,m-e,m+e,z,len(x));assert q in T,q
print(len(O),'행 불변 조건 통과, 사전 판정 구간',len(Q),'개 일치')
