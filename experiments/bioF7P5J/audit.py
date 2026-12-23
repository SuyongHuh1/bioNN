"""analysis.py와 코드를 나누지 않는 검산. NumPy 없이 cases.csv에서 다시 센다. 시뮬레이터를 따로 구현한 검증은 아니다."""
import csv
from math import sqrt
from statistics import mean,stdev
O={}
for r in csv.DictReader(open('cases.csv')): O[r['config'],int(r['seed']),int(r['stage'])]=([float(x) for x in r['one_step'].split()],[float(x) for x in r['two_step'].split()])
U=range(115000,115128);C={k[0] for k in O};assert len(C)==21 and all((c,u,0) in O for c in C for u in U)
for (c,u,s),(a,b) in O.items():
    assert all(x in (0,.25,.5,.75,1) for x in a) and all(x in (0,.5,1) for x in b)
    if not c.startswith('old'): assert len(a)==s+1
T=open('summary.txt').read();n=0
def iv(x,s=1,z=''): x=[s*a for a in x];m=mean(x);e=3.5*stdev(x)/sqrt(len(x));return '%+.2f [%.2f, %.2f]%s'%(m,m-e,m+e,z)
t=lambda c,s:[sum(O[c,u,s][0]) for u in U];d=lambda a,b:[x-y for x,y in zip(a,b)];of=lambda c:[mean(O[c,u,63][0][::8]) for u in U];la=lambda c:[mean(O[c,u,127][0][-4:]) for u in U]
L=['load-.02','load-.01','load-.005','load-.0025','load-.00125','load-0']
Q=[('1a 새-기존, 같은 16번',iv(d(t('new-16',3),t('old-16',3)))),('1b 새 16번-기존 1024번',iv(d(t('new-16',3),t('old-1024',3))))]+[('2 %s-%s'%(b,a),iv(d(t(b,63),t(a,63)))) for a,b in zip(L,L[1:])]+[('3 스펙트럼-가운데 빠르기',iv(d(t('load-spectrum',63),t('load-.0025',63)))),('4 자주 겪은 것: 묶은 스펙트럼-풀리지 않음',iv(d(of('often-coupled'),of('often-0')),100,'%p')),('5 넘칠 때 새것: 풀림-풀리지 않음',iv(d(la('full-.00125'),la('full-0')),100,'%p')),('6a 세포 512-256',iv(d(t('load-0',63),t('load-M256',63)))),('6b 세포 1024-512',iv(d(t('load-M1024',63),t('load-0',63)))),('7 틀린 순서 34%-없음',iv(d([mean(O['bad-.34',u,15][0]) for u in U],[mean(O['bad-0',u,15][0]) for u in U]),100,'%p'))]
for a,b in Q: assert '   '+a+' '+b in T,(a,b);n+=1
print(len(O),'행 불변 조건 통과, 사전 판정 구간',n,'개 일치')
