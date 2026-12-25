import csv,math
from collections import defaultdict
V=defaultdict(lambda:defaultdict(list));L=defaultdict(list)
for r in csv.DictReader(open('cases.csv')):
    if r['limit']!='256':continue
    k=r['world']+('' if r['part'] in('all','proc') else r['part'][-1])
    for c in'ab':V[r['arm'],k,c][r['seed']].append(100*float(r[c]))
    if r['world'] in('xor','both'):L[r['arm'],r['world']].append((float(r['link_same']),float(r['link_other'])))
P=lambda a,k,c:{s:sum(v)/len(v) for s,v in V[a,k,c].items()}
def ci(x):
    x=list(x);n=len(x);a=sum(x)/n;h=4.5*math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return f'{a:5.1f} [{a-h:.1f}, {a+h:.1f}]'
A=['n3','compete','wide','wide_none','wide_shuffled'];Q=[('xor','a'),('xor','b'),('both','a'),('both','b'),('mem','a'),('seq1','a'),('seq4','a'),('proc8','a'),('proc8','b')]
print('256회, 통째로 맞힌 %. 시드 평균 ±4.5 표준오차. a 겪은 것(proc8은 다음 한 장면), b 처음 보는 조합(proc8은 혼자 끝까지)')
for k,c in Q:
    for a in A:
        if (a,k,c) in V:print(f'{k:5s} {c} {a:13s}',ci(P(a,k,c).values()))
print('시드 짝차')
for p,q in[('compete','n3'),('wide','n3'),('wide','wide_none'),('wide','wide_shuffled')]:
    for k,c in Q:
        if (p,k,c) in V and (q,k,c) in V:print(f'{k:5s} {c} {p} - {q:13s}',ci(P(p,k,c)[s]-P(q,k,c)[s] for s in P(q,k,c)))
print('첫 자극끼리 이어진 세기: 같은 무리, 다른 무리, 같은 무리 쪽이 더 센 회로')
for (a,w),v in L.items():
    if a!='wide_none':print(f'{a:13s} {w:4s}',*(f'{sum(x)/len(x):.4f}' for x in zip(*v)),f'{sum(p>q for p,q in v)}/{len(v)}')
