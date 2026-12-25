import csv,json
from collections import defaultdict
V=defaultdict(dict);dead=defaultdict(set)
for r in csv.DictReader(open('cases.csv')):
    if r['limit']=='0':continue
    k=('slow ' if r['pace']=='slow' else '')+r['task'];V[r['arm'],k][r['seed']]=(100*float(r['right']),100*float(r['silent']))
    if r['limit']=='99999':dead[r['arm'],r['task'][:4]=='step'].add(r['seed'])
A=list(json.load(open('arms.json')))
for a in A:V[a,'chain']={s:(sum(V[a,f'step{k}'][s][0] for k in(4,5,6))/3,sum(V[a,f'step{k}'][s][1] for k in(4,5,6))/3) for s in V[a,'step4']}
def ci(x):
    n=len(x);m=sum(x)/n;return m,4.5*(sum((q-m)**2 for q in x)/(n-1)/n)**.5
g=lambda a,k:[V[a,k][s][0] for s in sorted(V[a,k])]
K=['order','gap','length','slow order','slow gap','step1','step2','step3','step4','step5','step6','chain']
print('맞힌 % / 침묵 %. 시드 평균 (폭주한 회로는 둘 중 하나 과제 50, 잇기 0). 끝은 폭주한 시드 수: 세계 1, 세계 2');print(f"{'':12s}",*(f'{k:>10s}' for k in K))
for a in A:print(f'{a:12s}',*(f"{sum(g(a,k))/12:5.0f}/{sum(v[1] for v in V[a,k].values())/12:<4.0f}" for k in K),len(dead[a,False]),len(dead[a,True]))
print('\n판정. 시드 평균이나 짝차 ±4.5 표준오차')
def J(n,x,op,t):
    m,h=ci(x);lo,hi=m-h,m+h;r=('지지' if lo>t else '기각' if hi<t else '미결') if op=='>' else ('지지' if hi<t else '기각' if lo>t else '미결');print(f'{n:44s}{m:6.1f} [{lo:.1f}, {hi:.1f}] {op} {t}  {r}')
d=lambda a,b,k:[x-y for x,y in zip(g(a,k),g(b,k))]
J('1 순서 slow',g('slow','order'),'>',90);J('1 간격 slow',g('slow','gap'),'>',90)
J('2 잇기 4~6째 slow',g('slow','chain'),'>',70);J('2 잇기 slow - r1',d('slow','r1','chain'),'>',10)
J('3 첫 걸음 slow',g('slow','step1'),'>',80)
J('4 잇기, 세기 x.7',g('slow_x.7','chain'),'>',50);J('4 잇기, 세기 x1.4',g('slow_x1.4','chain'),'>',50)
J('5 잇기 slow - layer',d('slow','layer','chain'),'>',0)
J('5 잇기 x.7: slow - layer',d('slow_x.7','layer_x.7','chain'),'>',0);J('5 잇기 x1.4: slow - layer',d('slow_x1.4','layer_x1.4','chain'),'>',0)
J('6 잇기 slow - slow_only',d('slow','slow_only','chain'),'>',40)
J('7 잇기 slow - mixed_test',d('slow','mixed_test','chain'),'>',40)
J('8 길이 slow',g('slow','length'),'<',70);J('8 느린 간격 slow',g('slow','slow gap'),'<',60)
J('9 잇기 TH_double',g('TH_double','chain'),'<',40);print('9 W0_double 폭주(세계 1, 2):',len(dead['W0_double',False]),len(dead['W0_double',True]),'(10 이상이면 예측대로)')
