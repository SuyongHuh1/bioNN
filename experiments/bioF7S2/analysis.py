import csv,json,os
from collections import defaultdict
from statistics import mean,stdev
K=json.load(open('arms.json'));S=range(K['seeds'][0],K['seeds'][1]+1);G=[str(g) for g in K['gaps']];D=defaultdict(float);Z=defaultdict(float)
for r in csv.DictReader(open('cases.csv')):k=(r['circuit'],r['task'],int(r['seed']),r['part']);D[k]=100*float(r['correct']);Z[k]=100*float(r['silent'])
def ci(v):m=mean(v);h=4.5*stdev(v)/len(v)**.5;return m,m-h,m+h
def show(v):return '%.1f [%.1f, %.1f]'%ci(v)
print(f'시드 {len(S)}개. 처음 보는 조합 / 길 찾기, 맞힌 % (침묵 %)\n'+' '*10+''.join(f'{"g"+g:>20s}' for g in G))
for c in K['circuits']:print(f'{c:10s}'+''.join('%20s'%('%.0f(%.0f) / %.0f(%.0f)'%tuple(mean(X[c,g,s,p] for s in S) for p in('new','path') for X in(D,Z))) for g in G))
print('\n겪은 조합 / 상황 세포의 겹침 / h 세포의 겹침')
for c in K['circuits']:print(f'{c:10s}'+''.join('%20s'%('%.0f / %.0f / %.0f'%tuple(mean(D[c,g,s,p] for s in S) for p in('seen','ov_g','ov_h'))) for g in G))
new=lambda c,g=G:[mean(D[c,x,s,'new'] for x in g) for s in S];path=lambda c,g=G:[mean(D[c,x,s,'path'] for x in g) for s in S];both=lambda c:[mean(min(D[c,x,s,'new'],D[c,x,s,'path']) for x in G) for s in S];sub=lambda a,b:[x-y for x,y in zip(a,b)]
print('\n간격 다섯의 평균: 처음 보는 조합, 길 찾기, 둘 가운데 낮은 쪽')
for c in K['circuits']:print(f'{c:10s} {show(new(c)):24s} {show(path(c)):24s} {show(both(c))}')
print('\n판정')
def J(n,v,op,t):m,l,h=ci(v);r='지지' if (l>t if op=='>' else h<t) else '기각' if (h<=t if op=='>' else l>=t) else '미결';print(f'{r} | {n} {op} {t} | {show(v)}')
J('1 near 처음 보는 조합',new('near'),'>',50);J('1 near 길 찾기',path('near'),'>',70)
for c in('R10','same12','same16','same20'):J(f'2 낮은 쪽 near-{c}',sub(both('near'),both(c)),'>',5)
J('3 near_96 처음 보는 조합',new('near_96'),'>',55);J('3 near_96 길 찾기',path('near_96'),'>',75);J('3 처음 보는 조합 near_96-R10_96',sub(new('near_96'),new('R10_96')),'>',30);J('3 낮은 쪽 near_96-same16_96',sub(both('near_96'),both('same16_96')),'>',5)
J('4 낮은 쪽 hear-same16',sub(both('hear'),both('same16')),'<',10);J('5 낮은 쪽 near_F-near',sub(both('near_F'),both('near')),'>',0);J('5 낮은 쪽 near_F-same16_F',sub(both('near_F'),both('same16_F')),'>',5)
g=[str(x) for x in K['diagnosis']['gaps']]
J('6 처음 보는 조합 cut_g-R10',sub(new('cut_g',g),new('R10',g)),'<',10);J('6 처음 보는 조합 cut_BY-R10',sub(new('cut_BY',g),new('R10',g)),'>',30);J('6 길 찾기 cut_BY-R10',sub(path('cut_BY',g),path('R10',g)),'>',-10)
print('\n역할이 나뉘었나 (hear, 간격 다섯의 평균. 배운 뒤 3분의 1을 끔)')
for p in('new','path'):print(p,'끄지 않음',show([mean(D['hear',x,s,p] for x in G) for s in S]),*[f'| {n} 끔 '+show([mean(D['hear',x,s,f'{p}_{k}'] for x in G) for s in S]) for n,k in(('가까운','nonear'),('먼','nofar'),('아무','norand'))])
if os.path.exists('battery.csv'):
    B=defaultdict(list)
    for r in csv.DictReader(open('battery.csv')):B[r['task'],r['part'],r['circuit']].append((int(r['seed']),100*float(r['correct']),100*float(r['silent'])))
    cs=K['battery']['circuits'];n=K['battery']['seeds'][1]-K['battery']['seeds'][0]+1;print(f'\n문제 한 벌, 시드 {n}개, 맞힌 %(침묵 %)\n'+' '*24+''.join(f'{c:>12s}' for c in cs))
    for t,p in dict.fromkeys(k[:2] for k in B):
        if p!='burst':print(f'{t+" "+p:24s}'+''.join('%12s'%('%.0f(%.0f)'%(sum(x[1] for x in B[t,p,c])/n,sum(x[2] for x in B[t,p,c])/n)) for c in cs))
b=[k for k in D if k[3]=='burst'];print('\n폭주',len(b),sorted({k[0] for k in b}))
