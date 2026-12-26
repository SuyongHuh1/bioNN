import csv,math,sys
from collections import defaultdict
V=defaultdict(lambda:defaultdict(list))
for r in csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'cases.csv')):
    if r['limit']=='256':
        k=1 if r['part'] in('cells','force') else 100
        for c in'ab':V[r['circuit'],r['part'],c][r['seed']].append(k*float(r[c]))
        V[r['circuit'],'used','a'][r['seed']].append(float(r['cells'])) if k==100 else 0
P=lambda c,w,k='a':{s:sum(v)/len(v) for s,v in V[c,w,k].items()}
def ci(x):
    x=list(x);n=len(x);a=sum(x)/n;s=4.5*math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return a,a-s,a+s
f=lambda c:'%.2f [%.2f, %.2f]'%c if abs(c[0])<10 and abs(c[2]-c[1])<5 else '%.1f [%.1f, %.1f]'%c
D=lambda a,b,w,k='a':[P(a,w,k)[s]-P(b,w,k)[s] for s in P(a,w,k)]
def judge(n,t,x,z,up=1):
    c=ci(x);r='지지' if (c[1]>z if up else c[2]<z) else '기각' if (c[2]<z if up else c[1]>z) else '미결';print(f'{n} {t} {">" if up else "<"} {z}: {f(c)} {r}')
CS=['drop','drop_rest4','drop_rest','t4_drop','t4_drop_rest','mem_rest','proc_rest','mix','mix_rest','mix_rest_big']
print('256회, 시드 여덟 평균 [±4.5 표준오차] %')
for c in CS:
    print(f'{c:13s}','  '.join(f'{n} {f(ci(P(c,w,k).values()))}' for w,k,n in(('mem','a','외우기'),('order','a','버리기'),('order','b','버리기 처음'),('proc','a','과정 다음'),('proc','b','과정 혼자'),('cells','a','답을 아는 이웃의 켜진 세포'),('cells','b','나머지'),('used','a','쓰인 세포')) if P(c,w,k)))
print('\n판정')
judge(1,'버리기 40틱 쉼-안 쉼',D('drop_rest','drop','order'),-10,0);judge(1,'버리기 4틱 쉼-안 쉼',D('drop_rest4','drop','order'),-10,0)
judge(2,'답을 아는 이웃의 켜진 세포 40틱 쉼-안 쉼',D('drop_rest','drop','cells'),0,0)
judge(3,'T4의 값: 버리기 40틱 쉼-안 쉼',D('t4_drop_rest','t4_drop','order'),0,0)
judge(4,'외우기만, 쉼',P('mem_rest','mem').values(),90);judge(4,'긴 과정만 혼자, 쉼',P('proc_rest','proc','b').values(),50)
judge(5,'섞음 두 배 외우기',P('mix_rest_big','mem').values(),90);judge(5,'섞음 두 배 긴 과정 혼자',P('mix_rest_big','proc','b').values(),60)
for c in('mix_rest','mix_rest_big'):judge(6,c+' 버리기',P(c,'order').values(),70,0)
print('\n보조')
print('외우기 mix_rest-mem_rest',f(ci(D('mix_rest','mem_rest','mem'))),'mix_rest_big-mem_rest',f(ci(D('mix_rest_big','mem_rest','mem'))))
print('과정 혼자 mix_rest-proc_rest',f(ci(D('mix_rest','proc_rest','proc','b'))),'mix_rest_big-proc_rest',f(ci(D('mix_rest_big','proc_rest','proc','b'))))
print('버리기 mix_rest-drop_rest',f(ci(D('mix_rest','drop_rest','order'))),'mix-drop',f(ci(D('mix','drop','order'))))
print('외우기 mix_rest-mix',f(ci(D('mix_rest','mix','mem'))),'과정 혼자',f(ci(D('mix_rest','mix','proc','b'))))
