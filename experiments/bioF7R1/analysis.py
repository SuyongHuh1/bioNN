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
J('1 순서 ref',g('ref','order'),'>',90);J('1 간격 ref',g('ref','gap'),'>',80)
for k in('order','gap'):J(f'2 {k} ref - mixed_test',d('ref','mixed_test',k),'>',20)
for k in('order','gap'):J(f'3 {k} ref - no_order',d('ref','no_order',k),'>',20)
J('4 순서 same_delay',g('same_delay','order'),'>',90);J('4 간격 ref - same_delay',d('ref','same_delay','gap'),'>',10)
for k in('order','gap'):J(f'5 {k} no_inh',g('no_inh',k),'>',80)
J('6 잇기 4~6째 ref',g('ref','chain'),'>',40);J('6 잇기 ref - no_inh',d('ref','no_inh','chain'),'>',30)
J('7 길이 ref',g('ref','length'),'<',70);J('8 느린 간격 ref',g('ref','slow gap'),'<',60)
W=[a for a in A if a.endswith(('half','double'))];ok=[a for a in W if ci(g(a,'order'))[0]>80 and ci(g(a,'gap'))[0]>70];print('9 절반·두 배에서 순서 80, 간격 70을 넘는 수:',len(ok),'/',len(W),'| 못 넘은 것:',*[a for a in W if a not in ok])
