import csv,sys,math
from collections import defaultdict
R=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')));W=['seen_whole','new_whole','new_up','new_low'];V=defaultdict(lambda:defaultdict(list));T=defaultdict(lambda:[0,0,0])
for r in R:
    if r['limit']!='4096':continue
    for c in W:V[r['world'],r['arm'],c][r['seed']].append(100*float(r[c]))
    t=T[r['world'],r['arm']];t[0]+=int(r['same_pairs']);t[1]+=int(r['same_right']);t[2]+=1
P=lambda w,a,c='new_whole':{s:sum(v)/len(v) for s,v in V[w,a,c].items()};av=lambda d:sum(d.values())/len(d)
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/max(n-1,1)/n);return a,a-4.5*s,a+4.5*s
def out(n,t,x,z):
    c=ci(list(x));print(f'{n} {t}: {c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]','' if n=='-' else '지지' if c[1]>z else '기각' if c[2]<z else '미결')
D=lambda w,a,b,c='new_whole':[P(w,a,c)[s]-P(w,b,c)[s] for s in P(w,a,c)]
print('4096회 (%): 겪은 조합 통째, 처음 보는 조합 통째, 위 네 줄(규칙), 아래 네 줄 | 같은 표시를 받은 첫 자극 짝 가운데 정말 같은 무리')
for w,a in dict.fromkeys((r['world'],r['arm']) for r in R):t=T[w,a];print(f'{w:6s} {a:7s}',' '.join(f'{av(P(w,a,c)):6.1f}' for c in W),f'| {t[1]}/{t[0]}')
print('판정 (4096회, 처음 보는 조합, 시드 짝차 평균 ±4.5 표준오차, %p)')
for m,z in((6,75),(8,75),(12,70)):out(1,f'자극 {m}: 표시 남김 (>{z})',P('xor',f'keep{m}').values(),z)
for m,z in((6,25),(8,25),(12,20)):out(2,f'자극 {m}: 표시 남김 - 통째 비움 (>{z})',D('xor',f'keep{m}',f'drop{m}'),z)
out(3,'자극 8 - 자극 4 (>-15)',D('xor','keep8','keep4'),-15)
out(4,'자극 6: 되쓰기 - 잘게 쪼개기 (>-10)',D('xor','keep6','split6'),-10)
out(5,'최근도 물음, 자극 8, 규칙: 표시 남김 - 통째 비움 (>15)',D('recent','keep8','drop8','new_up'),15)
out(6,'최근도 물음, 자극 8, 최근 자극: 표시 남김 (>90)',P('recent','keep8','new_low').values(),90)
print('보조');out('-','자극 12 - 자극 4',D('xor','keep12','keep4'),0);out('-','겪은 조합, 자극 12: 표시 남김',P('xor','keep12','seen_whole').values(),0)
