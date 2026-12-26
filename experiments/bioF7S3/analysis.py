import csv,json
from collections import defaultdict
from statistics import mean,stdev
K=json.load(open('arms.json'));S=range(K['seeds'][0],K['seeds'][1]+1);G=[str(g) for g in K['gaps']];D=defaultdict(float);Z=defaultdict(float);keys={}
for n in('cases.csv','battery.csv'):
    for r in csv.DictReader(open(n)):k=(r['circuit'],r['task'],int(r['seed']),r['part']);D[k]=100*float(r['correct']);Z[k]=100*float(r['silent']);keys[r['task'],r['part'],n]=1
def ci(v):m=mean(v);h=4.5*stdev(v)/len(v)**.5;return m,m-h,m+h
show=lambda v:'%.1f [%.1f, %.1f]'%ci(v);sub=lambda a,b:[x-y for x,y in zip(a,b)]
print(f'시드 {len(S)}개. 처음 보는 조합 / 길 찾기, 맞힌 % (침묵 %)\n'+' '*10+''.join(f'{"g"+g:>20s}' for g in G))
for c in K['circuits']:print(f'{c:10s}'+''.join('%20s'%('%.0f(%.0f) / %.0f(%.0f)'%tuple(mean(X[c,g,s,p] for s in S) for p in('new','path') for X in(D,Z))) for g in G))
A=lambda c,p:[mean(D[c,x,s,p] for x in G) for s in S];both=lambda c:[mean(min(D[c,x,s,'new'],D[c,x,s,'path']) for x in G) for s in S];T=lambda c,t,p='seen':[D[c,t,s,p] for s in S]
print('\n간격 다섯의 평균: 겪은 조합, 처음 보는 조합, 길 찾기, 둘 가운데 낮은 쪽, 상황 세포의 겹침')
for c in K['circuits']:print(f'{c:10s} {mean(A(c,"seen")):.0f}  {show(A(c,"new")):22s} {show(A(c,"path")):22s} {show(both(c)):22s} {mean(A(c,"ov_g")):.0f}')
cs=K['battery']['circuits'];print('\n문제 한 벌, 맞힌 %(침묵 %)\n'+' '*24+''.join(f'{c:>12s}' for c in cs))
for t,p,n in keys:
    if n=='battery.csv' and p!='burst':print(f'{t+" "+p:24s}'+''.join('%12s'%('%.0f(%.0f)'%(mean(T(c,t,p)),mean(Z[c,t,s,p] for s in S))) for c in cs))
print('\n판정')
def J(n,v,op,t):m,l,h=ci(v);r='지지' if (l>t if op=='>' else h<t) else '기각' if (h<=t if op=='>' else l>=t) else '미결';print(f'{r} | {n} {op} {t} | {show(v)}')
J('1 처음 보는 조합 event',A('event','new'),'>',60);J('1 길 찾기 event',A('event','path'),'>',90)
J('2 낮은 쪽 event-R10',sub(both('event'),both('R10')),'>',40);J('2 낮은 쪽 event-near',sub(both('event'),both('near')),'>',5)
J('3 낮은 쪽 event-time',sub(both('event'),both('time')),'>',0);J('3 여섯째까지 event-time',sub(T('event','chain','step6'),T('time','chain','step6')),'>',30)
J('4 처음 보는 조합 event-signal',sub(A('event','new'),A('signal','new')),'>',10);J('4 처음 보는 조합 event-trace',sub(A('event','new'),A('trace','new')),'>',10)
J('5 방해 자극 event-R10',sub(T('event','noise'),T('R10','noise')),'>',0)
J('6 풀리지 않음: 상황 없는 처음 보는 조합 event',T('event','hold84','new'),'<',20);J('6 풀리지 않음: 차례로 배운 뒤 첫 묶음 event',T('event','seq32','first_end'),'<',25)
print('\nS2가 건 실패 기준 (모두 지지되어야 통과)')
J('처음 보는 조합 event',A('event','new'),'>',75);J('길 찾기 event',A('event','path'),'>',75);J('여섯째까지 event-R10',sub(T('event','chain','step6'),T('R10','chain','step6')),'>',-10);J('방해 자극 event-R10',sub(T('event','noise'),T('R10','noise')),'>',-10)
b=[k for k in D if k[3]=='burst'];print('\n폭주',len(b),sorted({(k[0],k[1]) for k in b}))
W=[(c,g,p,64 if p=='new' else 60) for c in K['circuits'] for g in G for p in('new','path')]+[(c,t,p,n) for c in cs for t,p,n in(('noise','seen',80),('chain','step6',15),('hold84','new',40),('seq32','first_end',40))]
open('seeds.csv','w').write('circuit,task,part,trials,시드 순서대로 맞힌 횟수\n'+''.join(f'{c},{t},{p},{n},'+' '.join(str(round(D[c,t,s,p]*n/100)) for s in S)+'\n' for c,t,p,n in W))
