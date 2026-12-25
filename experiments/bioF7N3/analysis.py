import csv,math
from collections import defaultdict
V=defaultdict(lambda:defaultdict(list));U=defaultdict(list);L=defaultdict(list)
for r in csv.DictReader(open('cases.csv')):
    if r['limit'] not in('64','256'):continue
    k=r['world']+('' if r['part'] in('all','proc') else r['part'][-1])
    for c in'ab':V[r['arm'],k,c,r['limit']][r['seed']].append(100*float(r[c]))
    if r['limit']=='256':
        U[r['arm'],r['world']].append(int(r['used']))
        if r['arm']=='side' and r['world'] in('xor','both'):L[r['world']].append((float(r['link_same']),float(r['link_other'])))
P=lambda a,k,c,l='256':{s:sum(v)/len(v) for s,v in V[a,k,c,l].items()}
def ci(x):
    x=list(x);n=len(x);a=sum(x)/n;h=4.5*math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return f'{a:5.1f} [{a-h:.1f}, {a+h:.1f}]'
A=['none','side','shuffled'];Q=[('mem','a'),('xor','a'),('xor','b'),('both','a'),('both','b'),('seq1','a'),('seq4','a'),('proc8','a'),('proc8','b')]
print('통째로 맞힌 %. 시드 평균 ±4.5 표준오차. a 겪은 것(proc8은 다음 한 장면), b 처음 보는 조합(proc8은 혼자 끝까지)')
for k,c in Q:
    for a in A:
        if (a,k,c,'256') in V:print(f'{k:5s} {c} {a:8s}',ci(P(a,k,c).values()),'| 64회',ci(P(a,k,c,'64').values()) if (a,k,c,'64') in V and k[:3]!='seq' else '')
print('시드 짝차: side에서 뺀 값')
for k,c in Q:
    for a in('none','shuffled'):
        if (a,k,c,'256') in V:print(f'{k:5s} {c} side - {a:8s}',ci(P('side',k,c)[s]-P(a,k,c)[s] for s in P(a,k,c)))
print('첫 자극끼리 이어진 세기 (256회): 같은 무리, 다른 무리, 같은 무리 쪽이 더 센 회로')
for w,v in L.items():print(w,*(f'{sum(x)/len(x):.4f}' for x in zip(*v)),f'{sum(a>b for a,b in v)}/{len(v)}')
print('한 번이라도 쓰인 세포');[print(a,{w:round(sum(v)/len(v)) for (b,w),v in U.items() if b==a}) for a in A]
