import csv,sys,math
from collections import defaultdict
R=[r for r in csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'cases.csv'))];L=[r for r in R if r['limit']=='4096'];W=['seen_whole','new_whole','new_lines'];V=defaultdict(lambda:defaultdict(list));T=defaultdict(lambda:[0]*5)
for r in L:
    for c in W:V[r['world'],r['arm'],c][r['seed']].append(100*float(r[c]))
    if r['tags']:
        t=T[r['world'],r['arm']];t[0]+=1
        for i,c in enumerate(('tags','same_pairs','same_right','split_right')):t[i+1]+=int(r[c])
A=list(dict.fromkeys(r['arm'] for r in R));P=lambda w,a,c='new_whole':{s:sum(v)/len(v) for s,v in V[w,a,c].items()};av=lambda d:sum(d.values())/len(d)
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/max(n-1,1)/n);return a,a-4.5*s,a+4.5*s
def out(n,t,x,z):
    c=ci(list(x));print(f'{n} {t}: {c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]','' if n=='-' else '지지' if c[1]>z else '기각' if c[2]<z else '미결')
D=lambda w,a,b,c='new_whole':[P(w,a,c)[s]-P(w,b,c)[s] for s in P(w,a,c)]
print('4096회 (%): 겪은 조합 통째, 처음 보는 조합 통째, 줄 | 첫 자극 여덟에 쓰인 표시 수, 같은 표시를 받은 짝 가운데 정말 같은 무리')
for w in('xor','both'):
    for a in A:
        t=T.get((w,a));print(f'{w:5s} {a:10s}',' '.join(f'{av(P(w,a,c)):6.1f}' for c in W),f'| {t[1]/t[0]:.1f}, {t[3]}/{t[2]}' if t else '')
print('판정 (4096회, 시드 짝차 평균 ±4.5 표준오차, %p)')
out(1,'xor 처음 봄: 더함 (>75)',P('xor','add').values(),75)
out(2,'xor 처음 봄: 더함 - 없음 (>50)',D('xor','add','none'),50)
out(3,'both 처음 봄: 더함 - 없음 (>20)',D('both','add','none'),20)
out(4,'both 처음 봄: 더함 - 모음 (>0)',D('both','add','merge'),0)
for w in('xor','both'):out(5,f'{w} 처음 봄: 더함 - 아무 짝 (>10)',D(w,'add','anypair'),10)
for w in('xor','both'):out(6,f'{w} 겪음: 더함 - 없음 (>-5)',D(w,'add','none','seen_whole'),-5)
print('보조')
for w in('xor','both'):out('-',f'{w} 처음 봄: 더함 - 무리를 알려 줌',D(w,'add','given'),0)
out('-','xor 처음 봄: 더함 - 모음',D('xor','add','merge'),0)
