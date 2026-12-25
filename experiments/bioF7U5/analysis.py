import csv,sys,math
from collections import defaultdict,Counter
R=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')));W=['seen_whole','new_whole','new_lines','steady'];V=defaultdict(lambda:defaultdict(list));E=defaultdict(list)
for r in R:
    for c in W:V[r['world'],r['arm'],c,int(r['limit'])][r['seed']].append(100*float(r[c]))
    if r['limit']=='4096':E[r['world'],r['arm']].append(int(r['edits']))
A=list(dict.fromkeys(r['arm'] for r in R));P=lambda w,a,c,l=4096:{s:sum(v)/len(v) for s,v in V[w,a,c,l].items()};av=lambda d:sum(d.values())/len(d)
def ci(x):
    n=len(x);a=sum(x)/n;s=math.sqrt(sum((q-a)**2 for q in x)/max(n-1,1)/n);return a,a-4.5*s,a+4.5*s
def out(n,t,x,z):
    c=ci(list(x));print(f'{n} {t}: {c[0]:+.1f} [{c[1]:+.1f}, {c[2]:+.1f}]','' if n=='-' else '지지' if c[1]>z else '기각' if c[2]<z else '미결')
D=lambda w,a,b,c='new_whole':[P(w,a,c)[s]-P(w,b,c)[s] for s in P(w,a,c)]
print('4096회 (%): 겪은 조합 통째, 처음 보는 조합 통째, 줄 | 자리의 한결같음: 처음 -> 1024회 -> 4096회 | 고친 연결')
for w in('two','three'):
    for a in A:print(f'{w:5s} {a:12s}',' '.join(f'{av(P(w,a,c)):6.1f}' for c in W[:3]),'|',' '.join(f"{av(P(w,a,'steady',l)):5.1f}" for l in(0,1024,4096)),f'| {sum(E[w,a])/len(E[w,a]):.0f}')
print('스스로 맡은 차례의 가짓수 (회로 수, 48 가운데):',{w:len({(r['slots']) for r in R if r['world']==w and r['arm']=='self' and r['limit']=='4096'}) for w in('two','three')})
print('판정 (4096회, 시드 짝차 평균 ±4.5 표준오차, %p)')
for w in('two','three'):
    out(1,f'{w} 처음 봄: 스스로 - 정해 줌 (>-10)',D(w,'self','given'),-10)
    out(2,f'{w} 처음 봄: 스스로 - 제비 (>10)',D(w,'self','lottery'),10)
    out(3,f'{w} 처음 봄: 스스로 - 모두 엶 (>50)',D(w,'self','open'),50)
    out(4,f'{w} 자리의 한결같음: 스스로 (>95)',P(w,'self','steady').values(),95)
    out(5,f'{w} 처음 봄: 스스로 - 읽기만 (>10)',D(w,'self','self_read'),10)
    out(6,f'{w} 처음 봄: 스스로 - 아무 연결 (>0)',D(w,'self','self_random'),0)
    out(7,f'{w} 처음 봄: 길이가 매번 달라짐 (>75)',P(w,'self_vary','new_whole').values(),75)
print('보조')
for w in('two','three'):
    out('-',f'{w} 겪음: 스스로 - 모두 엶',D(w,'self','open','seen_whole'),0);out('-',f'{w} 겪음: 스스로 - 정해 줌',D(w,'self','given','seen_whole'),0)
