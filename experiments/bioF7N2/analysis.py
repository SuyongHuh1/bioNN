import csv,math
from collections import defaultdict
V=defaultdict(lambda:defaultdict(list));U=defaultdict(list);C=defaultdict(lambda:[0]*6)
for r in csv.DictReader(open('cases.csv')):
    if r['limit']!='256':continue
    k=r['world']+('' if r['part'] in('all','proc') else r['part'][-1])
    for c in'ab':V[r['arm'],k,c][r['seed']].append(100*float(r[c]))
    U[r['arm'],r['world']].append(int(r['used']))
    if r['part']=='all':
        n=[float(r[x]) for x in('right_n','right_change','right_fired','wrong_n','wrong_change','wrong_fired')];t=C[r['arm'],r['world']]
        for i in(0,3):t[i]+=n[i];t[i+1]+=n[i]*n[i+1];t[i+2]+=n[i]*n[i+2]
P=lambda a,k,c:{s:sum(v)/len(v) for s,v in V[a,k,c].items()}
def ci(x):
    x=list(x);n=len(x);a=sum(x)/n;h=4.5*math.sqrt(sum((q-a)**2 for q in x)/(n-1)/n);return f'{a:5.1f} [{a-h:.0f}, {a+h:.0f}]'
A=list(dict.fromkeys(a for a,_,_ in V));Q=[('mem','a'),('xor','a'),('xor','b'),('both','a'),('both','b'),('seq1','a'),('seq4','a'),('proc8','a'),('proc8','b')]
print('256회, 통째로 맞힌 %. 시드 평균 ±4.5 표준오차. a 겪은 것(proc8은 다음 한 장면), b 처음 보는 조합(proc8은 혼자 끝까지)')
print('회로     | '+' | '.join(f'{k} {c}' for k,c in Q))
for a in A:print(f'{a:8s} | '+' | '.join(ci(P(a,k,c).values()) if (a,k,c) in V else '-' for k,c in Q))
print('base와의 시드 짝차')
for a in A:
    if a!='base':print(f'{a:8s} | '+' | '.join(ci(P(a,k,c)[s]-P('base',k,c)[s] for s in P(a,k,c)) if (a,k,c) in V else '-' for k,c in Q))
print('한 번이라도 쓰인 세포');[print(f'{a:8s}',{w:round(sum(v)/len(v)) for (b,w),v in U.items() if b==a}) for a in A]
print('답 장면에서 바뀐 양과 켜진 세포 (129~256회): 맞혔을 때, 틀렸을 때, 비')
for (a,w),t in C.items():
    r,q=t[1]/max(1,t[0]),t[4]/max(1,t[3]);print(f'{a:8s} {w:5s} {r:8.2f} {q:8.2f} {q/max(r,1e-9):5.2f} | {t[2]/max(1,t[0]):6.1f} {t[5]/max(1,t[3]):6.1f}')
