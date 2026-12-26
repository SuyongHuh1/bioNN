import csv,json
from collections import defaultdict
V=defaultdict(dict)
for r in csv.DictReader(open('cases.csv')):V[r['arm'],r['world'],r['task']][r['seed']]=(float(r['right']),float(r['silent']),int(r['dead']))
J=json.load(open('arms.json'));g=lambda a,k,t='pair':[V[a,str(k),t][s][0] for s in sorted(V[a,str(k),t])]
def ci(x):n=len(x);m=sum(x)/n;return m,4.5*(sum((q-m)**2 for q in x)/(n-1)/n)**.5
print('맞힌 % / 침묵 % (폭주한 시드). 찍거나 침묵하거나 폭주하면 50. 칸: 앞자극의 수\n'+' '*12+''.join(f'{k:>12}' for k in(2,3,4,6,8,12)))
for a in J['arms']:print(f'{a:12s}'+''.join((lambda v:f"{sum(x[0] for x in v)/len(v):6.0f}/{sum(x[1] for x in v)/len(v):.0f}({sum(x[2] for x in v)})".rjust(12))(list(V[a,str(k),'pair'].values())) if k in J['sizes'][a] else ' '*11+'-' for k in(2,3,4,6,8,12)))
for k,t in(('xor','seen'),('xor','new'),('mem','seen')):v=list(V['new',k,t].values());print('큰 세계',k,t,f"{sum(x[0] for x in v)/len(v):.0f}/{sum(x[1] for x in v)/len(v):.0f} 폭주 {sum(x[2] for x in v)}/{len(v)}")
print('\n판정. 시드 평균이나 짝차 ±4.5 표준오차')
def T(n,x,op,t):
    m,h=ci(x);lo,hi=m-h,m+h;r=('지지' if lo>t else '기각' if hi<t else '미결') if op=='>' else ('지지' if hi<t else '기각' if lo>t else '미결');print(f'{n:38s}{m:6.1f} [{lo:.1f}, {hi:.1f}] {op} {t}  {r}')
M=lambda a:[sum(q)/3 for q in zip(*(g(a,k) for k in(2,4,8)))];d=lambda x,y:[p-q for p,q in zip(x,y)]
T('1 own - fixed, 2 4 8 평균',d(M('own'),M('fixed')),'<',10);T('1 own, 여덟',g('own',8),'<',75)
for k in(2,4,8):T(f'2 new, {k}',g('new',k),'>',75)
T('3 new - fixed, 여덟',d(g('new',8),g('fixed',8)),'>',10)
for k in(3,6,12):T(f'4 new, 고를 때 안 본 크기 {k}',g('new',k),'>',70)
T('5 new - new_cut, 2 4 8 평균',d(M('new'),M('new_cut')),'>',25)
for a in('new_HP_x.7','new_HP_x1.4'):T(f'6 {a}, 2 4 8 평균',M(a),'<',75)
T('7 큰 세계 xor 처음',g('new','xor','new'),'<',20);T('7 큰 세계 외우기',g('new','mem','seen'),'<',50)
