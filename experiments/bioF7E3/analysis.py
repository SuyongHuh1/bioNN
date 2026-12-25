import csv,math,sys
from collections import defaultdict
V=defaultdict(lambda:defaultdict(list));H=defaultdict(lambda:[0,0,[]])
for r in csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')):
    k=r['world'],r['arm']
    if r['part']=='all':
        V[k+('겪음',)][r['seed']].append(100*float(r['x']));V[k+('처음',)][r['seed']].append(100*float(r['y']))
    else:h=H[k+(r['part'][-1],)];h[0]+=float(r['x']);h[1]+=float(r['y']);h[2].append(float(r['groups']))
P=lambda *k:{s:sum(v)/len(v) for s,v in V[k].items()}
def ci(x):
    x=list(x);n=len(x);a=sum(x)/n;s=4.5*math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-s,a+s
f=lambda c:'%.1f [%.1f, %.1f]'%c
print('256회, 시드 여덟 평균 [±4.5 표준오차]. 뒤는 두 자극을 다 들은 이웃의 수와, 켜진 그 이웃이 맞는 장면 쪽으로 기운 비율')
A={}
for w,a,_ in V:A.setdefault(w,[]).append(a) if a not in A.get(w,[]) else 0
for w in A:
    for a in A[w]:
        h=H[w,a,'3'];print(f"{w} {a:13s} 겪음 {f(ci(P(w,a,'겪음').values())):22s} 처음 {f(ci(P(w,a,'처음').values())):22s} | {sum(h[2])/len(h[2]):.1f} "+(f'{100*h[1]/h[0]:.1f}%' if h[0] else '-'))
v=lambda c,z,up:'지지' if (c[1]>z if up else c[2]<z) else '기각' if (c[2]<z if up else c[1]>z) else '미결'
print('판정 (겪은 조합)')
for w in A:
    c=ci(P(w,'all','겪음').values());print(w,'모두 없앰 > 85:',f(c),v(c,85,1))
    for a in A[w]:
        if a.startswith('no_') and a!='no_fixed_big':
            p,q=P(w,a,'겪음'),P(w,'all','겪음');c=ci(p[s]-q[s] for s in p);print(w,a,'되돌림 < 0:',f(c),v(c,0,0))
        if a.startswith('only_'):c=ci(P(w,a,'겪음').values());print(w,a,'하나만 < 70:',f(c),v(c,70,0))
p,q=P('order4','no_fixed_big','겪음'),P('order4','no_fixed','겪음');print('보조: 바뀌는 자극, 세포 네 배 - 그대로',f(ci(p[s]-q[s] for s in p)))
